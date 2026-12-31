"""Compare observed Argo Applications without equating a GitOps app to a Console record."""

from collections import defaultdict

from console_mode import MODES, STATES, console_status

LABELS = {
    "strong": "Sources et identités concordantes",
    "divergent": "Même dépôt et destination, écarts à examiner",
    "other-destination": "Autre destination",
    "candidate": "Création à étudier",
    "empty": "Usage à confirmer",
    "ambiguous": "Rapprochement ambigu",
}

ACTIONS = {
    "strong": "Vérifier le suivi réel, les politiques et la fiche Console avant toute reprise.",
    "divergent": "Comparer les révisions, les valeurs et les rendus avec l’Application GitOps existante.",
    "other-destination": "Localiser les charges et les volumes dans les deux destinations.",
    "candidate": "Confirmer le besoin avec le projet et exclure un déploiement Console existant.",
    "empty": "Confirmer l’usage réel. Une liste vide ne prouve pas l’abandon.",
    "ambiguous": "Résoudre les correspondances ou les conflits de suivi avant toute décision.",
}


def identities(app):
    """Use the actual resource namespace when reported, including cross-destination cases."""
    return {(app["cluster"], r.get("namespace") or app["destination"], r.get("group") or "",
             r["kind"], r["name"]) for r in app["resources"]
            if app["cluster"] and (r.get("namespace") or app["destination"]) and r.get("name")
            and r.get("kind") and not r.get("hook")}


def producers(app):
    return {s["repositoryKey"] for s in app["sources"] if s["repositoryKey"] and (s["path"] or s["chart"])}


def same_id(x, y, key):
    value = x["labels"].get(key)
    return bool(value and value == y["labels"].get(key))


def compare_peer(x, y, left, right, tracked):
    differences = []
    if not same_id(x, y, "environment.id"):
        differences.append("environmentId")
    if not same_id(x, y, "repository.id"):
        differences.append("repositoryId")
    same_destination = all(x[k] and x[k] == y[k] for k in ("cluster", "destination"))
    if not same_destination:
        differences.append("destination")
    if x["conflictingSources"] or y["conflictingSources"] or not x["sources"] or len(x["sources"]) != len(y["sources"]):
        differences.append("sources")
    for a, b in zip(x["sources"], y["sources"]):
        differences.extend(k for k in a if a[k] != b[k])
        if a["inline"] or b["inline"] or a["unsupported"] or b["unsupported"]:
            differences.append("unverifiedValues")
        if not (a["resolvedRevision"] and a["repositoryKey"]):
            differences.append("unverifiedRevision")
    if not left or not right:
        differences.append("missingResourceList")
    elif left != right:
        differences.append("identities")
    if not tracked:
        differences.append("parent")
    return dict(name=y["name"], sync=y["sync"], health=y["health"], namespace=y["destination"],
                cluster=y["cluster"], sameDestination=bool(same_destination), resourceCount=len(right),
                shared=len(left & right), differences=sorted(set(differences)),
                policyDifferences=sorted(k for k in x["policy"] if x["policy"][k] != y["policy"][k]))


def enrich(data):
    apps = data["applications"]
    resources = {name: identities(app) for name, app in apps.items()}
    owners = defaultdict(set)
    for name, keys in resources.items():
        for key in keys:
            owners[key].add(name)
    parents = defaultdict(set)
    for edge in data["dependencies"]:
        if edge["relation"] in ("manages", "owns") and edge["source"].startswith("Application/"):
            parents[edge["target"]].add(edge["source"].split("/", 1)[1])
    results = {}
    for group in data["projects"]:
        for env in group["environments"]:
            env["kind"] = ("Mixed" if env["roots"] or env["managed"] or env["infrastructure"]
                           else "Fully legacy") if env["direct"] else (
                               "GitOps workloads" if env["managed"] else "Infrastructure only")
            for name in env["direct"]:
                app = apps[name]
                keys = resources[name]
                shared = defaultdict(list)
                for key in sorted(keys):
                    for other in owners[key] - {name}:
                        shared[other].append(key)
                matches = []
                for peer in env["managed"]:
                    other = apps[peer]
                    if not (same_id(app, other, "repository.id") or producers(app) & producers(other)):
                        continue
                    tracked = parents["Application/" + peer].intersection(env["roots"])
                    matches.append(compare_peer(app, other, keys, resources[peer], tracked))
                if len(matches) > 1:
                    category = "ambiguous"
                elif matches:
                    match = matches[0]
                    if not match["sameDestination"]:
                        category = "other-destination"
                    elif not match["differences"]:
                        category = "strong"
                    else:
                        category = "divergent"
                elif (shared or data["selector"] or not app["cluster"] or not app["destination"]
                      or not app["labels"].get("repository.id") or not producers(app)):
                    category = "ambiguous"
                else:
                    category = "candidate" if keys else "empty"
                results[name] = dict(category=category, roots=env["roots"], environment=env["name"],
                                     environmentKind=env["kind"],
                                     project=group["name"], application=name, resourceCount=len(keys),
                                     sync=app["sync"], health=app["health"], cluster=app["cluster"],
                                     namespace=app["destination"], matches=matches,
                                     overlaps={n: shared[n] for n in sorted(shared)},
                                     action=ACTIONS[category])
    data["counterparts"] = results
    return data


def decision_report(root, snapshot, decisions):
    """Self-contained review list with explicit evidence for every direct app."""
    from collections import Counter
    from html import escape
    from snapshot import dump, save

    counts = Counter(d["category"] for d in decisions)
    dump(root / "applications.json", dict(capturedAt=snapshot["capturedAt"], zone=snapshot["zone"],
                                         canApply=False, counts=counts, applications=decisions))
    page = ['''<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Applications directes · Comparaison GitOps</title>
<style>
*{box-sizing:border-box}body{max-width:1180px;margin:auto;padding:28px;color:#18344c;background:#f4f7fa;font:15px/1.5 system-ui}
h1{line-height:1.15}nav{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
input,select,button{padding:10px;font:inherit;color:inherit;max-width:100%;border:1px solid #aec1cd;border-radius:6px;background:white}
input{flex:1;min-width:220px}button,summary,select{cursor:pointer}details{background:white;border-radius:8px;margin:6px 0}
summary{display:grid;grid-template-columns:1fr 2fr 1.5fr 32px;align-items:center;gap:10px;padding:12px}
summary:after{content:"+";font-size:20px}details[open] summary:after{content:"−"}summary:hover{background:#e2eef5}
code,details{overflow-wrap:anywhere}article{padding:0 16px 14px}small{color:#486079}b{color:#8e420c}
.stats{background:#12354c;color:white;border-radius:8px;display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));padding:16px}
strong{font-size:26px;display:block;color:#9ceadd}li{margin-bottom:5px}
@media(max-width:720px){body{padding:14px}summary{grid-template-columns:1fr}summary:after{display:none}}
</style><main><h1>Applications directes et correspondances GitOps</h1>''',
            escape(f"{snapshot['context'] or 'Export local'} · {snapshot['zone'] or 'zone inconnue'} · {snapshot['capturedAt']}"),
            '<p>Une correspondance GitOps ne confirme ni la présence d’un déploiement Console ni la propriété '
            'des ressources. Vérifier le suivi avant toute création ou suppression.</p><div class="stats">']
    for key, text in LABELS.items():
        page.append(f'<div><strong>{counts[key]}</strong>{text}</div>')
    page.append('</div><nav><input id="q" placeholder="Projet, environnement ou Application" type="search">'
                '<select id="category" aria-label="Correspondance"><option value="">Tous les cas</option>')
    for key, text in LABELS.items():
        page.append(f'<option value="{key}">{text}</option>')
    for key, text in MODES.items():
        page.append(f'<option value="{key}">{text}</option>')
    page.append('''<option value="overlap">Identités communes</option><option value="no-root">Sans racine visible</option>
</select><button id="toggle">Tout déplier</button></nav><small id="count"></small>''')
    order = ("candidate", "empty", "strong", "other-destination", "divergent", "ambiguous")
    for d in sorted(decisions, key=lambda x: (order.index(x["category"]), x["application"])):
        tags = [d["category"], d["consoleMode"]]
        if d["overlaps"]:
            tags.append("overlap")
        if not d["roots"]:
            tags.append("no-root")
        page.append(f'<details data-tags="{" ".join(tags)}"><summary><span>{escape(d["project"])}'
                    f'<br><small>{escape(d["environment"])}</small></span><code>{escape(d["application"])}</code>'
                    f'<span>{LABELS[d["category"]]}</span></summary><article>')
        page.append('<b>' + escape(d["action"]) + '</b>')
        page.append('<p>' + escape(f'{d["cluster"]}/{d["namespace"]} · {d["sync"]} · {d["health"]} · '
                                   f'{d["resourceCount"]} identités · Console {d["console"]}') + '</p>')
        page.append("<p>" + MODES[d["consoleMode"]] + " · " + STATES[d["configuration"]] + "</p>")
        page.append('Racine · ' + escape(', '.join(d["roots"]) or "aucune racine visible"))
        for m in d["matches"]:
            page.append('<p>GitOps · <code>' + escape(m["name"]) + '</code> · ' +
                        escape(f'{m["cluster"]}/{m["namespace"]} · {m["sync"]} · {m["health"]}') + '</p>')
            page.append('Écarts de sources, de destination ou d’identités · ' +
                        escape(', '.join(m["differences"]) or 'aucun écart visible') + '<br>')
            page.append('Politiques · ' + escape(', '.join(m["policyDifferences"]) or 'aucun écart visible'))
        for peer, keys in d["overlaps"].items():
            kinds = Counter(k[3] for k in keys)
            page.append(f'<p><b>{len(keys)} identités communes avec {escape(peer)}</b><br>' +
                        escape(', '.join(f'{k} × {v}' for k, v in sorted(kinds.items()))) + '</p>')
        page.append('</article></details>')
    page.append('''</main><script>
const rows = [...document.querySelectorAll('details')], query = document.querySelector('#q'),
category = document.querySelector('#category'), toggle = document.querySelector('#toggle');
function filter(){
  let count=0;
  for(const row of rows){
    const matches = !category.value || row.dataset.tags.split(' ').includes(category.value);
    row.hidden = !matches || !row.textContent.toLowerCase().includes(query.value.trim().toLowerCase());
    if(!row.hidden) count++;
  }
  document.querySelector('#count').textContent=count+' / '+rows.length+' Applications';
}
query.oninput=category.onchange=filter;filter();
toggle.onclick=()=>{const show=toggle.textContent==='Tout déplier';for(const row of rows)row.open=show;
toggle.textContent=show?'Tout replier':'Tout déplier'};
</script></html>''')
    save(root / "applications.html", "\n".join(page))
    return counts

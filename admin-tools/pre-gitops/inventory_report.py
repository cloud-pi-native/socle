"""Standalone inventory view. Render only selected identifiers and status fields."""

from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile

from counterparts import LABELS

KINDS = ("Fully legacy", "Mixed", "GitOps workloads", "Infrastructure only")


def code(value):
    return "<code>" + escape(value or "—") + "</code>"


def status(value):
    style = "ok" if value == "Synced" else "warn"
    return f'<span class="{style}">{escape(value)}</span>'


def write_report(path, context, namespace, selector, graph, projects, other, review, items, snapshot):
    apps = {a["metadata"]["name"]: a for a in items if a.get("kind") == "Application"}
    project_count = sum(a.get("kind") == "AppProject" for a in items)
    timestamp = datetime.fromisoformat(snapshot["capturedAt"]).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    decisions = snapshot["counterparts"]
    classifications = {(g["projectId"], g["name"], e["name"]): e["kind"] for g in snapshot["projects"] for e in g["environments"]}
    counts = Counter(g["kind"] for g in projects)
    rows = [r for g in projects for r in g["environments"].values()]
    destinations = [d for row in rows for d in row["destinations"]]
    naming = Counter(d["naming"] for d in destinations)
    phases = Counter(d["phase"] for d in destinations)

    def sync(name):
        state = (apps[name].get("status") or {}).get("sync")
        return (state.get("status") if isinstance(state, dict) else state) or "Unknown"

    def node(name, role):
        project = apps[name].get("spec", {}).get("project")
        parents = sorted(graph.parents["Application/" + name])
        links = " · Parent " + ", ".join(map(code, parents)) if parents else ""
        return (f'<div class="node">{role} &nbsp; {code(name)} &nbsp; {status(sync(name))}'
                f'<br><small>Uses AppProject {code(project)}{links}</small></div>')

    parts = [f'<div class="meta">{escape(context)} / {escape(namespace)} · {timestamp}</div>',
             '<h1>Argo CD migration inventory</h1>',
             f'<p>{len(apps)} Applications · {project_count} AppProjects · {len(projects)} deployment projects'
             f' · {len(rows)} environments</p>']
    if selector:
        parts.append(f'<p class="warn">Partial inventory. Label filter {code(selector)} can exclude parents.</p>')
    parts.append('<div class="stats">')
    parts.extend(f'<div><b class="num">{counts[k]}</b>{k}</div>' for k in KINDS)
    parts.append('</div><h2>Namespaces and synchronization</h2>')
    parts.append(f'<p>{len(destinations)} environment destinations · ' +
                 ' · '.join(f'{naming[k]} {k}' for k in ('conformant', 'legacy', 'mismatch', 'unknown')) + '</p>')
    parts.append(f'<p>Argo CD reports {sum(d["sync"] == "Synced" for d in destinations)} Namespace resources Synced. '
                 f'Kubernetes checks — {phases["Active"]} Active with matching IDs, '
                 f'{phases["Not checked"]} not checked, '
                 f'{len(destinations) - phases["Active"] - phases["Not checked"]} require review.</p>')
    for key, label in (("app", "GitOps workloads"), ("direct", "Direct workloads"), ("infrastructure", "Infrastructure")):
        states = Counter(sync(name) for row in rows for name in row[key])
        if states:
            parts.append(f'<p>{label} · ' + ' · '.join(f'{n} {escape(s)}' for s, n in sorted(states.items())) + '</p>')
    parts.append('<h2>Project dependencies</h2>')
    for name, app in sorted(apps.items()):
        for resource in (app.get("status") or {}).get("resources") or []:
            if resource.get("kind") == "ApplicationSet" and resource.get("namespace", namespace) == namespace:
                owner = "ApplicationSet/" + resource["name"]
                roots = sum(owner in graph.parents[root] for root in graph.roots)
                if roots:
                    parts.append(f'<p>{code(name)} → {code(owner)} → {roots} root Applications</p>')
    parts.append('<p>Roots group their tracked children. '
                 'AppProject references describe permissions, not startup order.</p>')
    parts.append(f'<p>Direct Applications with shared resource identities · {sum(bool(v["overlaps"]) for v in decisions.values())}</p>')
    filters = KINDS + ("Resource overlap", "Environment without root", "Unverified namespace", "Namespace issue", "OutOfSync", "Unknown")
    parts.append('<nav><input id="q" type="search" placeholder="Search project, Application, namespace or cluster" '
                 'aria-label="Search"><select id="type" aria-label="Project filter"><option value="">All projects</option>'
                 + ''.join(f'<option>{k}</option>' for k in filters)
                 + f'</select><button id="expand">Expand all</button></nav><small id="count">{len(projects)} projects</small>')

    for group in projects:
        environments = group["environments"]
        kind = group["kind"]
        tags = {kind}
        checks = [d for row in environments.values() for d in row["destinations"]]
        if any(d["phase"] == "Not checked" for d in checks):
            tags.add("Unverified namespace")
        if any(d["naming"] != "conformant" or d["phase"] not in ("Active", "Not checked")
               or d["sync"] in ("OutOfSync", "Unknown") for d in checks):
            tags.add("Namespace issue")
        for row in environments.values():
            if row["direct"] and not row["roots"]:
                tags.add("Environment without root")
            if any(decisions[n]["overlaps"] for n in row["direct"]):
                tags.add("Resource overlap")
            for key in ("roots", "app", "direct", "infrastructure"):
                tags.update(sync(n) for n in row[key])
        summary = " · ".join(sorted({d["phase"] for d in checks}))
        if "Namespace issue" in tags:
            summary = "Check namespace"
        elif all(d["sync"] == "Synced" for d in checks):
            summary += " · Synced"
        opened = " open" if kind in ("Mixed", "Fully legacy") else ""
        style = "warn" if opened else "ok"
        parts.append(f'<details class="project" data-tags="{escape("|".join(sorted(tags)))}"{opened}>'
                     f'<summary><strong>{escape(group["name"])}</strong><span class="{style}">{kind}</span>'
                     f'<span>{escape(", ".join(sorted(environments)))}</span><span>{escape(summary)}</span></summary>')
        for env, row in sorted(environments.items()):
            kind_env = classifications[group["projectId"], group["name"], env]
            parts.append(f'<article><b>{escape(env)}</b> · {kind_env}')
            if row["direct"] and not row["roots"]:
                parts.append('<p class="warn">No visible GitOps root</p>')
            for d in row["destinations"]:
                parts.append(f'<div>{code(d["cluster"])} / {code(d["namespace"])}</div>'
                             f'<small>Name {escape(d["naming"])} · Kubernetes {escape(d["phase"])}'
                             f' · Argo CD Namespace {escape(d["sync"])}</small>')
                if d["expected"] and d["expected"] != d["namespace"]:
                    parts.append(f'<div class="warn">Expected {code(d["expected"])}</div>')
            for root in sorted(row["roots"]):
                parts.append(node(root, "Root"))
                managed = sorted(t for rel, t in graph.outgoing["Application/" + root]
                                 if rel == "manages" and t.startswith("AppProject/"))
                if managed:
                    parts.append('<div>Manages ' + ', '.join(map(code, managed)) + '</div>')
            parts.append('<div class="branch">')
            for key, role in (("infrastructure", "Infrastructure"), ("app", "Workload")):
                for name in row[key]:
                    parts.append(node(name, role))
                    if not graph.parents["Application/" + name]:
                        parts.append('<small>Parent unconfirmed</small>')
            parts.append('</div>')
            for name in row["direct"]:
                decision = decisions[name]
                parts.append('<div class="direct">' + node(name, "Direct workload"))
                parts.append(escape(LABELS[decision["category"]]))
                for match in decision["matches"]:
                    parts.append(f'<div>GitOps · {code(match["name"])} · {status(match["sync"])}</div>')
                for peer, keys in decision["overlaps"].items():
                    parts.append(f'<div>Shared identities · {len(keys)} · {code(peer)}</div>')
                parts.append('</div>')
            parts.append('</article>')
        parts.append('</details>')

    if other:
        reasons = {r["application"]: ", ".join(r["reasons"]) for r in review}
        parts.append(f'<h2>Other Applications</h2><details><summary><strong>{len(other)} outside project groups</strong>'
                     f'<span>{len(review)} to review</span></summary><article>')
        for name in other:
            parts.append(node(name, escape(reasons.get(name, "Other"))))
        parts.append('</article></details>')
    parts.append('<p class="meta">Read-only snapshot. Projects absent from Argo CD cannot be classified. '
                 'Namespace verification only covers explicitly configured destinations.</p>')
    template = Path(__file__).with_name("inventory.template.html").read_text(encoding="utf-8")
    page = template.replace("<!-- inventory -->", "\n".join(parts))
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(page)
            output.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)

"""Analyse hors ligne des Applications Argo CD d'une zone Console."""
import argparse
import json
from collections import Counter
from decimal import InvalidOperation
from pathlib import Path


TRACKING = "argocd.argoproj.io/tracking-id"
CASCADE = "resources-finalizer.argocd.argoproj.io"
STORAGE = {"Cluster", "PersistentVolumeClaim", "PersistentVolume", "StatefulSet", "VolumeSnapshot"}
ROUTES = {"Ingress", "Route", "HTTPRoute", "Gateway"}
REVIEW = [
    "Socle vérifie la fraîcheur des exports, le suivi Argo CD et le rendu complet de la zone.",
    "Le projet confirme les sources, les valeurs, les routes et les données témoins.",
    "Socle mesure les besoins simultanés face aux quotas et teste la restauration des sauvegardes.",
    "Les deux équipes comparent les options et leurs coûts. helmReleaseName reste une hypothèse.",
    "Avant accord, définir le gel des écritures et les critères d'arrêt. Répéter le transfert du suivi et le retour arrière en environnement isolé.",
]


def unique(rows, key, value):
    hits = [row for row in rows if value and row.get(key) == value]
    return hits[0] if len(hits) == 1 else {}


def sources(spec):
    return spec.get("sources") or ([spec["source"]] if spec.get("source") else [])


def repository(project, source):
    def url(repo):
        return repo.get("repoURL") or (
            project["gitlabGroup"].rstrip("/") + "/" + repo["internalRepoName"] + ".git"
        )
    hits = [r for r in project["repositories"] if url(r) == source.get("repoURL")]
    return hits[0] if len(hits) == 1 else {}


def inspect_sources(project, app, issues):
    spec = app["spec"]
    items = sources(spec)
    producers = [s for s in items if s.get("path") or s.get("chart")]
    refs = Counter(s["ref"] for s in items if s.get("ref"))
    if spec.get("source") and spec.get("sources"):
        issues.append("Les champs source et sources coexistent.")
    if len(producers) != 1:
        issues.append("Impossible d’isoler une source de manifestes unique. Garder les sources ensemble.")
    if len(items) > 2 or any(n != 1 for n in refs.values()):
        issues.append("Références multiples ou répétées à examiner.")
    sync = app.get("status", {}).get("sync")
    sync = sync if isinstance(sync, dict) else {}
    revisions = sync.get("revisions") or [sync.get("revision")]
    used = set()
    result = []
    for i, source in enumerate(items):
        repo = repository(project, source)
        if not repo.get("id") or not unique(project["repositories"], "id", repo["id"]):
            repo = {}
            issues.append("Dépôt absent ou ambigu dans la Console.")
        producer = source in producers
        if source.get("chart") or (producer and source.get("ref")) or (not producer and not source.get("ref")):
            issues.append("Chart distant ou rôle de source non pris en charge.")
        helm = source.get("helm", {})
        files = []
        for path in helm.get("valueFiles", []):
            ref = None
            if path.startswith("$"):
                prefix, _, path = path.partition("/")
                ref = prefix[1:]
                used.add(ref)
                if refs[ref] != 1 or not path:
                    issues.append("Référence de valeurs externe non résolue.")
            if not path or path.startswith("/") or ".." in path.split("/") or ":" in path or "?" in path:
                issues.append("Chemin de valeurs à vérifier.")
                path = None
            files.append({"ref": ref, "path": path})
        revision = source.get("targetRevision")
        resolved = revisions[i] if len(revisions) == len(items) else None
        if not resolved:
            issues.append("Révision synchronisée non attestée.")
        if not revision:
            issues.append("Révision demandée implicite.")
        inline = [k for k in ("values", "valuesObject", "parameters", "fileParameters") if k in helm]
        if inline:
            issues.append("Vérifier la reprise des valeurs Helm intégrées et des paramètres.")
        result.append(dict(repositoryId=repo.get("id"), repository=repo.get("internalRepoName"),
                           producer=producer, ref=source.get("ref"), path=source.get("path"),
                           chart=source.get("chart"), targetRevision=revision, resolvedRevision=resolved,
                           releaseName=helm.get("releaseName"), inline=inline, valueFiles=files))
    if refs.keys() - used:
        issues.append("Dépôt de valeurs sans référence utilisée.")
    return result


def compare_policy(app, target, issues):
    old, new = app["spec"], target["spec"]
    changes = []
    for field in ("destination", "syncPolicy", "ignoreDifferences", "revisionHistoryLimit"):
        if old.get(field) != new.get(field):
            changes.append(field)
    for field in ("automated", "syncOptions", "retry"):
        if (old.get("syncPolicy") or {}).get(field) != (new.get("syncPolicy") or {}).get(field):
            changes.append("syncPolicy." + field)
    if sources(old) != sources(new):
        changes.append("sources")
        for field in ("valuesObject", "values", "parameters", "fileParameters", "valueFiles", "releaseName"):
            if [s.get("helm", {}).get(field) for s in sources(old)] != [
                s.get("helm", {}).get(field) for s in sources(new)
            ]:
                changes.append("helm." + field)
    before, after = [obj["metadata"].get("finalizers") or [] for obj in (app, target)]
    if set(before) != set(after):
        changes.append("finalizers")
    if any(f.startswith(CASCADE) for f in set(after) - set(before)):
        issues.append("La cible ajoute un finaliseur de suppression en cascade.")
    if changes:
        issues.append("Écarts de configuration à examiner indépendamment du nommage.")
    return dict(application=target["metadata"]["name"], appProject=new["project"], changes=changes)


def index_render(docs, namespace, issues):
    result = {}
    hooks = []
    for doc in docs:
        meta, kind = doc["metadata"], doc["kind"]
        group, _, _ = doc["apiVersion"].rpartition("/")
        ns = meta.get("namespace", namespace)
        key = f"{group}/{kind}:{ns}/{meta['name']}"
        annotations = meta.get("annotations") or {}
        if annotations.get("argocd.argoproj.io/hook") or annotations.get("helm.sh/hook"):
            hooks.append(key)
            continue
        if key in result:
            issues.append("Identité dupliquée dans un rendu.")
        result[key] = doc
    return result, sorted(hooks)


def compare_render(evidence, namespace, tracked, issues):
    if not evidence.get("current") or not evidence.get("target"):
        issues.append("Rendus actuel et cible incomplets.")
        return None
    target_ns = evidence.get("targetApplication", {}).get("spec", {}).get("destination", {}).get("namespace")
    old, hooks = index_render(evidence["current"], namespace, issues)
    new, next_hooks = index_render(evidence["target"], target_ns or namespace, issues)
    if not tracked or Counter(old.keys()) != Counter(tracked):
        issues.append("Le suivi des ressources ne confirme pas le rendu actuel.")
    removed = sorted(old.keys() - new.keys())
    added = sorted(new.keys() - old.keys())
    changed = sorted(k for k in old.keys() & new.keys() if old[k] != new[k])
    selectors = [k for k in changed if old[k].get("spec", {}).get("selector") !=
                 new[k].get("spec", {}).get("selector")]
    if removed or added:
        issues.append("Identités modifiées. Vérifier les créations et suppressions.")
    if selectors:
        issues.append("Sélecteurs modifiés. Vérifier les champs immuables et le routage des Services.")
    if hooks or next_hooks:
        issues.append("Examiner les hooks et leurs règles de suppression.")
    affected = {k: (old.get(k) or new[k])["kind"] for k in removed + added + changed}
    return dict(removed=removed, added=added, changed=changed, changedSelectors=selectors,
                storage=sorted(k for k, kind in affected.items() if kind in STORAGE),
                routes=sorted(k for k, kind in affected.items() if kind in ROUTES),
                currentHooks=hooks, targetHooks=next_hooks)


def classify(meta, project):
    labels = meta.get("labels") or {}
    kind = labels.get("dso/type")
    tracked = (meta.get("annotations") or {}).get(TRACKING)
    owned = meta.get("ownerReferences")
    project_id = labels.get("dso/project.id")
    slug = labels.get("dso/project.slug") or labels.get("dso/projet")
    if (project_id and project_id != project["id"]) or (slug and slug != project["slug"]):
        return "ambiguë"
    if not project_id and slug != project["slug"]:
        return "ambiguë"
    if kind in ("root", "infrastructure"):
        return "infrastructure"
    if tracked or owned or kind == "app":
        return "gérée"
    if not kind and project_id and labels.get("app.kubernetes.io/managed-by") == "dso-console":
        return "directe"
    return "ambiguë"


def analyse_app(project, app, baseline, resources, evidence, names, options):
    meta, spec = app["metadata"], app["spec"]
    name = meta["name"]
    labels = meta.get("labels") or {}
    dest = spec.get("destination", {})
    namespace = dest.get("namespace")
    env_id = labels.get("dso/environment.id")
    env = unique(project["environments"], "id", env_id) if env_id else unique(
        project["environments"], "name", labels.get("dso/environment"))
    category = classify(meta, project)
    issues = []
    row = dict(application=name, appProject=spec.get("project"), category=category,
               environment=env.get("name"), environmentId=env.get("id"), cluster=dest.get("name"),
               namespace=namespace, owners=[r["name"] for r in meta.get("ownerReferences") or []],
               tracking=bool((meta.get("annotations") or {}).get(TRACKING)), issues=issues)
    if names[name] != 1 or meta.get("namespace") != project["argoNamespace"]:
        issues.append("Nom dupliqué ou namespace Argo CD inattendu.")
        row["category"] = "ambiguë"
        return row
    env_matches = env and labels.get("dso/environment", env.get("name")) == env.get("name")
    if not env_matches:
        issues.append("Environnement Console absent ou incohérent.")
    if category == "gérée" and not row["owners"] and not row["tracking"]:
        issues.append("Le type app est déclaré sans propriétaire ni suivi attesté.")
    if category == "gérée":
        row["sources"] = inspect_sources(project, app, issues)
    if category != "directe":
        if category == "ambiguë":
            issues.append("Confirmer le projet et le propriétaire de cette Application.")
        return row

    rows = inspect_sources(project, app, issues)
    row["sources"] = rows
    producers = [r for r in rows if r["producer"]]
    repo_id = labels.get("dso/repository.id")
    if (not env_id or not env_matches or not namespace or not dest.get("name")
            or dest["name"] != env.get("cluster") or namespace != env.get("namespace", namespace)
            or not repo_id or len(producers) != 1 or producers[0]["repositoryId"] != repo_id
            or labels.get("dso/repository", producers[0]["repository"]) != producers[0]["repository"]):
        issues.append("Rapprochement Console incertain. Vérifier les identifiants, la destination et le dépôt.")
        row["category"] = "ambiguë"
    old = unique(baseline, "name", name)
    if old.get("tracking"):
        row["category"] = "ambiguë"
    if old.get("sameSpec") is not True or old.get("tracking") or old.get("project") != spec.get("project"):
        issues.append("État initial absent ou divergent.")
    if old.get("sync") != "Synced" or old.get("health") != "Healthy" or old.get("operation") != "Succeeded":
        issues.append("Santé et synchronisation initiales à confirmer.")
    tracked = [(r.get("tracking") or "").split(":", 1)[1] for r in resources
               if (r.get("tracking") or "").startswith(name + ":")]
    row["tracked"] = sorted(tracked)
    if any("/Cluster:" in key or "/StatefulSet:" in key or "/PersistentVolumeClaim:" in key for key in tracked):
        issues.append("Ressource persistante suivie. Identifier les données et leur sauvegarde.")
    if not tracked:
        issues.append("Aucune ressource suivie attestée.")
    claims = [{k: r.get(k) for k in ("namespace", "name", "uid", "volume")}
              for r in resources if r.get("kind") == "PersistentVolumeClaim"
              and (not r.get("namespace") or r["namespace"] == namespace)]
    if claims:
        row["candidatePVCs"] = claims
        issues.append("PVC inventorié. Confirmer son rattachement et conserver les UID et volumes.")
    if target := evidence.get("targetApplication"):
        target_name = target["metadata"]["name"]
        if target_name != name and names[target_name]:
            issues.append("Le nom cible existe déjà dans l'inventaire Argo CD.")
        row["target"] = compare_policy(app, target, issues)
    else:
        issues.append("Application cible absente. Politiques et valeurs à comparer.")
    if options:
        from local_helm import RenderError, simulate
        if row["category"] != "directe" or "current" in evidence or "target" in evidence:
            raise RenderError("Application ambiguë ou rendus déjà fournis.")
        simulation = simulate(app, rows, **options)
        row["helm"] = simulation["helm"]
        issues.append("Simulation à configuration constante. Vérifier séparément la configuration cible.")
        if target and target["spec"].get("destination") != dest:
            issues.append("La simulation conserve la destination initiale.")
        comparison = compare_render(simulation, namespace, tracked, issues)
        if "variant" in simulation:
            variant = dict(current=simulation["current"], target=simulation["variant"])
            warnings = []
            row["fullnameOverrideComparison"] = compare_render(variant, namespace, tracked, warnings)
            row["fullnameOverrideComparison"]["issues"] = warnings
        evidence = simulation
    else:
        comparison = compare_render(evidence, namespace, tracked, issues)
    if comparison:
        issues.append("Confirmer les révisions, les valeurs et les versions utilisées pour les deux rendus.")
        row["comparison"] = comparison
        if comparison["storage"] or any(doc["kind"] in STORAGE for doc in evidence["current"]):
            issues.append("Stockage à préserver. Vérifier les volumes et la restauration des données.")
        if comparison["routes"]:
            issues.append("Routes modifiées. Tester la continuité HTTPS.")
    row["issues"] = list(dict.fromkeys(issues))
    return row


def quota_checks(quotas):
    if not quotas:
        return ["Quotas et consommation inconnus."]

    from kubernetes.utils.quantity import parse_quantity

    checks = []
    for quota in quotas:
        hard, used = quota.get("hard", {}), quota.get("used", {})
        extra = quota.get("extra", {})
        if not hard or hard.keys() - used.keys():
            checks.append("Relevé de quota incomplet.")
        for key in sorted(hard.keys() & used.keys()):
            try:
                remaining = parse_quantity(hard[key]) - parse_quantity(used[key])
                if key not in extra:
                    checks.append(f"Surcoût de coexistence inconnu pour {key}.")
                    continue
                need = parse_quantity(extra[key])
                if need < 0:
                    checks.append(f"Surcoût négatif à vérifier pour {key}.")
                elif need > remaining:
                    if remaining <= 0:
                        checks.append(f"Quota atteint pour {key}.")
                    checks.append(f"Capacité insuffisante pour {key} en cas de coexistence.")
            except (InvalidOperation, ValueError, TypeError):
                checks.append(f"Quantité illisible pour {key}.")
    return checks


def analyse(platform, project, inventory, baseline=(), resources=(), evidence=None, helm_options=None):
    helm_options = helm_options or {}
    evidence = evidence or {}
    apps = [a for a in inventory["items"] if a.get("kind") == "Application"]
    names = Counter(a["metadata"]["name"] for a in apps)
    rows = [analyse_app(project, a, baseline, resources,
                        evidence.get("applications", {}).get(a["metadata"]["name"], {}), names,
                        helm_options.get(a["metadata"]["name"]))
            for a in sorted(apps, key=lambda a: a["metadata"]["name"])]
    issues = []
    if helm_options.keys() - {row["application"] for row in rows if "helm" in row}:
        raise RenderError("Rendu réservé à une Application directe identifiée sans ambiguïté.")
    targets = Counter(row["target"]["application"] for row in rows if "target" in row)
    if any(n > 1 for n in targets.values()):
        issues.append("Plusieurs Applications visent le même nom cible.")
    if evidence.get("applications", {}).keys() - names.keys():
        issues.append("Des rendus ne correspondent à aucune Application inventoriée.")
    if set(names) - {item["name"] for item in baseline}:
        issues.append("État initial incomplet pour la zone.")
    if {item["name"] for item in baseline} - set(names):
        issues.append("Des Applications de l'état initial manquent dans l'inventaire.")
    if not project["environments"]:
        issues.append("Aucun environnement Console fourni.")
    if not rows:
        issues.append("Aucune Application dans l'inventaire.")
    if project.get("deployments") is None:
        issues.append("Déploiements Console inconnus.")
    elif project["deployments"]:
        issues.append("Déploiements Console déjà présents. Vérifier la réconciliation de toute la zone.")
    environments = []
    for env in project["environments"]:
        checks = []
        if not any(r["environmentId"] == env["id"] for r in rows):
            checks.append("Environnement absent de l'inventaire Argo CD.")
        quotas = evidence.get("quotas", {}).get(env["id"], [])
        checks.extend(quota_checks(quotas))
        readings = [{k: q[k] for k in ("hard", "used", "extra") if k in q} for q in quotas]
        environments.append(dict(name=env["name"], cluster=env["cluster"], quotas=readings, issues=checks))
    return dict(phase="analysis", canApply=False, selectedStrategy=None,
                scope=dict(platform=platform, project=project["slug"], projectId=project["id"],
                           zone=project["zone"], environments=environments),
                issues=issues, applications=rows, review=REVIEW)


def markdown(plan):
    scope = plan["scope"]
    lines = [f"# Analyse pré-GitOps de {scope['project']} sur {scope['platform']}, zone {scope['zone']}",
             "", "Instantanés locaux. Aucune stratégie retenue. Aucune bascule autorisée.", ""]
    lines.extend("- " + issue for issue in plan["issues"])
    for env in scope["environments"]:
        lines.append(f"\n## {env['name']} sur {env['cluster']}\n")
        lines.extend("- " + issue for issue in env["issues"])
        for quota in env["quotas"]:
            lines.append("\n`" + json.dumps(quota, ensure_ascii=False) + "`")
    for app in plan["applications"]:
        lines.append(f"\n## {app['application']} ({app['category']})\n")
        lines.append(f"AppProject `{app['appProject']}`, environnement `{app['environment']}`, "
                     f"namespace `{app['namespace']}`.\n")
        if app.get("tracked"):
            lines.append(f"Argo CD suit {len(app['tracked'])} ressources dans le relevé fourni.\n")
        if "helm" in app:
            lines.extend(["| Simulation | Identités perdues | Nouvelles identités | Sélecteurs modifiés à nom constant |",
                          "| --- | ---: | ---: | ---: |"])
            for key, label in (("comparison", "Release cible"), ("fullnameOverrideComparison", "Avec fullnameOverride")):
                if key in app:
                    diff = app[key]
                    lines.append(f"| {label} | {len(diff['removed'])} | {len(diff['added'])} | "
                                 f"{len(diff['changedSelectors'])} |")
            lines.append("")
        for issue in app["issues"]:
            lines.append("- " + issue)
        for key, title in (("sources", "Sources dans l'ordre Argo CD"), ("target", "Application cible"),
                           ("candidatePVCs", "PVC à rapprocher"),
                           ("helm", "Simulation Helm à configuration constante"),
                           ("comparison", "Écarts entre les rendus"),
                           ("fullnameOverrideComparison", "Essai avec fullnameOverride")):
            if key in app:
                lines.extend(["", "### " + title, "", "```json",
                              json.dumps(app[key], ensure_ascii=False, indent=2), "```"])
    lines.append("\n## Points à valider\n")
    lines.extend("- " + item for item in plan["review"])
    return "\n".join(lines)


def load_renders(data, pairs):
    import yaml
    for name, current, target in pairs:
        entries = data.setdefault("evidence", {}).setdefault("applications", {})
        entry = entries.setdefault(name, {})
        for key, path in (("current", current), ("target", target)):
            if key in entry:
                raise ValueError
            with Path(path).open(encoding="utf-8") as stream:
                entry[key] = [doc for doc in yaml.safe_load_all(stream) if doc is not None]


def main():
    import yaml
    from local_helm import RenderError
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", required=True)
    for name in ("project", "inventory", "baseline", "resources", "evidence"):
        parser.add_argument("--" + name, type=Path, required=name in ("project", "inventory"))
    parser.add_argument("--format", choices=("json", "md"), default="json")
    parser.add_argument("--renders", nargs=3, action="append", default=[],
                        metavar=("APPLICATION", "ACTUEL.yaml", "CIBLE.yaml"),
                        help="Paire de rendus YAML par Application directe")
    parser.add_argument("--helm", nargs=3, action="append", default=[],
                        metavar=("APPLICATION", "DÉPÔT_LOCAL", "RELEASE_CIBLE"))
    parser.add_argument("--fullname-override", nargs=2, action="append", default=[], metavar=("APPLICATION", "NOM"))
    parser.add_argument("--values-repo", nargs=2, action="append", default=[], metavar=("APPLICATION", "DÉPÔT"))
    parser.add_argument("--kube-version")
    args = vars(parser.parse_args())
    options = {}
    version = args.pop("kube_version")
    for name, directory, release in args.pop("helm"):
        if not version or name in options:
            parser.error("Fournir --kube-version et un seul --helm par Application.")
        options[name] = dict(directory=directory, release=release, kube_version=version, override=None, external=None)
    for flag, key in (("fullname_override", "override"), ("values_repo", "external")):
        for name, value in args.pop(flag):
            if name not in options or options[name][key] is not None or not value:
                parser.error("Option Helm en double ou sans Application associée.")
            options[name][key] = value
    pairs = args.pop("renders")
    fmt = args.pop("format")
    try:
        data = {k: json.loads(v.read_text(encoding="utf-8")) if isinstance(v, Path) else v
                for k, v in args.items() if v is not None}
        load_renders(data, pairs)
        plan = analyse(**data, helm_options=options)
        print(markdown(plan) if fmt == "md" else json.dumps(plan, ensure_ascii=False, indent=2))
    except RenderError as error:
        parser.error(str(error))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, yaml.YAMLError):
        parser.error("Export illisible ou structure incorrecte. Vérifier les fichiers JSON et YAML et les doublons de rendus.")


if __name__ == "__main__":
    main()

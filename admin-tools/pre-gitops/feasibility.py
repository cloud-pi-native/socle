"""Read-only assessment of a single project's reconciliation scope."""

import re
from collections import Counter
from uuid import UUID

from analyse import STORAGE, compare_render, quota_checks, unique
from snapshot import application
from console_mode import generation_mode, reconcile, repo_key

GATES = {
    "versionsVerified": "Confirmer le contrat de déploiement des versions Console et charts installées.",
    "zoneReviewed": "Comparer le rendu de toute la zone, y compris les environnements sans déploiement.",
    "ownershipTested": "Répéter le transfert du suivi Argo CD et vérifier les finaliseurs.",
    "rollbackTested": "Tester le retour arrière et les critères d’arrêt avec l’équipe projet.",
}


def valid_id(value):
    try:
        return str(UUID(value or "")) == value
    except ValueError:
        return False


def source_mapping(app, project, issue):
    """Match exact Git URLs by digest. Keep value files in their original order."""
    sources = app["sources"]
    producers = [s for s in sources if s["path"] or s["chart"]]
    if not sources:
        issue("missing", "no-source", "Exporter la spécification complète de l’Application.")
        return
    if len(producers) != 1 or app["conflictingSources"]:
        issue("blocked", "sources", "Impossible de conserver une source productrice unique par Application.")
        return
    main = producers[0]
    refs = [s for s in sources if s is not main]
    if (main["ref"] or main["chart"] or len(refs) > 1 or
            any(not s["ref"] or s["valueFiles"] for s in refs)):
        issue("blocked", "references", "Le modèle étudié attend un dépôt Git et au plus une référence de valeurs.")
        return
    for s in sources:
        if s["unsupported"]:
            issue("blocked", "options", "Options de source ou chemins non représentés. Comparer les spécifications.")
        if s["inline"]:
            issue("assisted", "inline", "Externaliser et valider les valeurs intégrées ou paramètres Helm avant import.")
        if s["releaseName"]:
            issue("blocked", "release", "Le modèle étudié ne transmet pas le nom de release Helm explicite.")
        if not s["resolvedRevision"] or not s["targetRevision"]:
            issue("missing", "revision", "Confirmer les révisions demandées et résolues pour chaque dépôt.")
    values = []
    for path in main["valueFiles"]:
        external = path and path.startswith("$")
        if external:
            prefix, _, path = path.partition("/")
            if not refs or prefix != "$" + refs[0]["ref"]:
                issue("blocked", "reference", "Résoudre la référence de valeurs externe.")
                return
        if not path or path.startswith("/") or ".." in path.split("/"):
            issue("missing", "path", "Vérifier le chemin du fichier de valeurs.")
            return
        values.append(dict(type="external" if external else "internal", path=path))
    if refs and not any(v["type"] == "external" for v in values):
        issue("blocked", "unused-ref", "La référence externe ne fournit aucun fichier de valeurs.")
        return
    if main["path"] and (main["path"].startswith("/") or ".." in main["path"].split("/")):
        issue("missing", "chart-path", "Vérifier le chemin du chart dans le dépôt.")
    if not project:
        return
    repositories = project.get("repositories", [])
    mapped = []
    for source in [main, *refs]:
        matches = []
        for repo in repositories:
            key = repo_key(project, repo)
            if key and key == source["repositoryKey"]:
                matches.append(repo)
        if len(matches) != 1 or not unique(repositories, "id", matches[0].get("id")):
            issue("missing", "repository", "Rapprocher chaque URL Git avec un dépôt Console unique.")
            return
        mapped.append(matches[0])
    labels = app["labels"]
    if (mapped[0]["id"] != labels.get("repository.id") or
            labels.get("repository") != mapped[0].get("internalRepoName")):
        issue("missing", "repository-id", "Les labels du dépôt et le référentiel Console divergent.")
    source = dict(repositoryId=mapped[0]["id"], type="git", path=main["path"],
                  targetRevision=main["targetRevision"], useExternalValues=bool(refs), valueSources=values)
    if refs:
        source["externalValuesRef"] = dict(repositoryId=mapped[1]["id"], ref=refs[0]["ref"],
                                           targetRevision=refs[0]["targetRevision"])
    return source


def compare(app, evidence, report, issue, helm, raw):
    tracked = [f"{r['group'] or ''}/{r['kind']}:{r['namespace'] or app['destination']}/{r['name']}"
               for r in app["resources"] if not r["hook"]]
    if not tracked:
        issue("missing", "tracking", "Recenser les ressources suivies par Argo CD.")
    storage = any(r["kind"] in STORAGE for r in app["resources"])
    restored = evidence.get("restoreTested") is True
    target = evidence.get("targetApplication")
    if target:
        projected = application(target)
        report["target"] = projected["name"]
        report["targetAppProject"] = projected["appProject"]
        report["targetPolicy"] = projected["policy"]
        if projected["conflictingSources"] or any(s["unsupported"] for s in projected["sources"]):
            issue("blocked", "target-options", "La cible contient des options non reproductibles.")
        if projected["policy"]["custom"] or "?" in projected["policy"]["syncOptions"]:
            issue("assisted", "custom-target", "Vérifier les options de synchronisation de la cible.")
        if (not projected["appProject"] or projected["cluster"] != app["cluster"]
                or projected["destination"] != app["destination"] or projected["namespace"] != app["namespace"]):
            issue("blocked", "destination", "La cible change la destination ou le namespace Argo CD.")
        if projected["policy"] != app["policy"]:
            issue("assisted", "policy", "Aligner synchronisation, suppression en cascade et finaliseurs de la cible.")
        if [{k: v for k, v in s.items() if k != "resolvedRevision"} for s in projected["sources"]] != [
                {k: v for k, v in s.items() if k != "resolvedRevision"} for s in app["sources"]]:
            issue("assisted", "source-diff", "Comparer les sources et les valeurs de la cible avant tout transfert.")
    else:
        issue("missing", "target", "Fournir l’Application cible générée par la version installée de dso-env.")
    if app["policy"]["syncOptions"] and not target:
        issue("missing", "sync-options", "Comparer les options de synchronisation actuelles à celles produites par dso-env.")
    if app["policy"]["custom"] or "?" in app["policy"]["syncOptions"]:
        issue("assisted", "custom-policy", "Vérifier les règles de synchronisation non reproductibles.")
    if helm:
        issue("missing", "simulation", "La simulation de nommage doit être complétée par le rendu cible réel.")
        if not raw:
            issue("missing", "original", "Fournir l’Application originale en entrée locale pour le rendu Helm.")
        elif not report.get("mapping"):
            issue("missing", "helm-repo", "Confirmer les dépôts Console avant la simulation.")
        else:
            fresh = application(raw)
            fields = ("uid", "generation", "namespace", "sources", "cluster", "destination", "policy")
            if any(fresh[k] != app[k] for k in fields):
                issue("missing", "drift", "L’Application a changé depuis l’export. Refaire l’inventaire.")
            else:
                from local_helm import RenderError, simulate
                import yaml
                mapping = report["mapping"]
                entries = [dict(repositoryId=(mapping["externalValuesRef"] if s["ref"] else mapping)["repositoryId"],
                                resolvedRevision=s["resolvedRevision"]) for s in app["sources"]]
                try:
                    evidence = simulate(raw, entries, **helm)
                    report["helm"] = evidence["helm"]
                except (RenderError, OSError, yaml.YAMLError):
                    issue("missing", "helm", "Échec du rendu local. Vérifier les commits, options et dépendances.")
    if evidence.get("current") and evidence.get("target"):
        warnings = []
        diff = compare_render(evidence, app["destination"], tracked, warnings)
        report["comparison"] = diff
        report["warnings"] = warnings
        storage |= bool(diff["storage"]) or any(d["kind"] in STORAGE for d in evidence["current"])
        if diff["removed"] or diff["added"]:
            issue("assisted", "identity", f"Préserver les identités. {len(diff['removed'])} disparitions et {len(diff['added'])} créations.")
        if diff["changedSelectors"]:
            issue("assisted", "selectors", "Vérifier les sélecteurs immuables et le routage des Services.")
        if diff["changed"]:
            issue("assisted", "changed", "Examiner les objets modifiés à nom constant, notamment les routes et volumes.")
        if warnings:
            issue("missing", "equivalence", "Confirmer le suivi, les identités et les hooks du rendu.")
        if evidence.get("variant"):
            variant = dict(current=evidence["current"], target=evidence["variant"])
            report["fullnameOverrideComparison"] = compare_render(variant, app["destination"], tracked, [])
            count = len(report["fullnameOverrideComparison"]["changedSelectors"])
            if count:
                issue("assisted", "override", f"fullnameOverride modifie encore {count} sélecteurs.")
    else:
        issue("missing", "renders", "Comparer les deux rendus aux révisions et valeurs vérifiées.")
    if storage and not restored:
        issue("missing", "storage", "Identifier les volumes et tester la restauration des données persistantes.")


def assess(snapshot, group, console, evidence, simulations, originals):
    pid = group["projectId"]
    project = unique(console, "id", pid)
    findings, reports, drafts = [], [], []
    envs = group["environments"]
    apps = snapshot["applications"]
    names = {name for e in envs for key in ("direct", "managed", "infrastructure", "roots") for name in e[key]}
    nodes = {"Application/" + n for n in names} | {"AppProject/" + apps[n]["appProject"] for n in names if apps[n]["appProject"]}
    dependencies = [edge for edge in snapshot["dependencies"]
                    if edge["source"] in nodes or edge["target"] in nodes and edge["target"] != "AppProject/dso-project"]
    versions = sorted({s["targetRevision"] for e in envs for n in e["roots"] + e["infrastructure"]
                       for s in apps[n]["sources"] if s["targetRevision"] and s["path"] in ("charts/dso-env", "charts/dso-ns")})
    plan = dict(capturedAt=snapshot["capturedAt"], context=snapshot["context"], project=group["name"], projectId=pid, zone=snapshot["zone"], kind=group["kind"],
                consoleVersion=snapshot["consoleVersion"], chartRevisions=versions, environments=envs,
                dependencies=dependencies, findings=findings, applications=reports,
                selectedStrategy=None, canApply=False, phase="analysis")
    scoped = bool(project and snapshot["zone"] and project.get("zone") == snapshot["zone"]
                  and project.get("slug") == group["name"] and project.get("argoNamespace") == snapshot["namespace"])
    mode = generation_mode(project) if scoped else "unknown"
    plan["consoleMode"] = mode
    plan["consoleCapturedAt"] = project.get("capturedAt") if scoped else None
    plan["deploymentCount"] = len(project["deployments"]) if scoped and isinstance(project.get("deployments"), list) else None
    plan["managedApplications"] = [
        dict(application=n, environment=e["name"], configuration=reconcile(project, apps[n], mode)[1] if scoped else "unknown")
        for e in envs for n in e["managed"]]
    if not any(e["direct"] for e in envs):
        plan["classification"] = "no-direct-app"
        return plan

    current = None
    plan["namespaceEvidence"] = {}
    plan["quotas"] = {}

    def issue(level, code, message):
        entry = dict(level=level, code=code, message=message, application=current)
        if entry not in findings:
            findings.append(entry)

    if snapshot["selector"] or any(r["projectId"] in (None, pid) for r in snapshot["review"]):
        issue("missing", "scope", "Compléter l’inventaire de zone et lever les ambiguïtés de rattachement.")
    if not snapshot["consoleVersion"] or not all(any(v.startswith(prefix) for v in versions)
                                                 for prefix in ("dso-env-", "dso-ns-")):
        issue("missing", "versions", "Identifier les versions du backend Console et des charts GitOps.")
    if not project:
        issue("missing", "console", "Fournir le projet Console, ses environnements, dépôts et déploiements de la zone.")
    else:
        if not scoped:
            issue("missing", "zone", "Confirmer projet, zone et namespace Argo CD de l’export Console.")
        if project.get("deployments") != []:
            issue("missing", "deployments", "Vérifier les déploiements existants et exclure les doublons.")
        if Counter(e["name"] for e in project["environments"]) != Counter(e["name"] for e in envs):
            issue("missing", "environments", "Rapprocher tous les environnements de la zone avec la Console.")
    if mode == "repositories":
        issue("missing", "repository-mode", "Avant le premier déploiement, vérifier la reprise de tous les dépôts infra dans chaque environnement de la zone.")
    checks = evidence.get("projects", {}).get(pid, {})
    for gate, message in GATES.items():
        if checks.get(gate) is not True:
            issue("missing", gate, message)

    for env in envs:
        current = None
        record = unique(project.get("environments", []), "name", env["name"])
        if len(env["roots"]) != 1 or len(env["infrastructure"]) != 1:
            issue("missing", "infrastructure", "Vérifier la racine et l’infrastructure de " + env["name"])
        for n in env["roots"] + env["infrastructure"] + env["managed"]:
            if apps[n]["sync"] != "Synced" or apps[n]["health"] != "Healthy":
                issue("missing", "zone-sync", "Vérifier l’état Argo CD de " + n)
        if len(env["destinations"]) != 1:
            issue("missing", "destinations", "Vérifier les destinations multiples ou absentes de " + env["name"])
        for dest in env["destinations"]:
            if dest["naming"] in ("legacy", "mismatch"):
                issue("blocked", "namespace", "Le nom calculé diffère du namespace utilisé dans " + env["name"])
            if dest["naming"] == "unknown" or dest["phase"] != "Active" or dest["sync"] != "Synced":
                issue("missing", "namespace-proof", "Vérifier directement le namespace de " + env["name"])
        ids = {apps[n]["labels"].get("environment.id") for n in env["direct"] + env["infrastructure"]} - {None}
        env_id = record.get("id") or (next(iter(ids)) if len(ids) == 1 else None)
        quotas = evidence.get("quotas", {}).get(env_id, [])
        plan["quotas"][env["name"]] = [{k: q[k] for k in ("hard", "used", "extra") if k in q} for q in quotas]
        claims = evidence.get("claims", {}).get(env_id, [])
        if env_id not in evidence.get("claims", {}):
            issue("missing", "pvc-inventory", "Recenser les PVC de " + env["name"] + ", y compris ceux créés par les opérateurs.")
        if claims:
            plan["namespaceEvidence"][env["name"]] = [
                {k: c.get(k) for k in ("name", "uid", "volume")} for c in claims]
            if checks.get("claimsReviewed") is not True:
                issue("missing", "claims", "Rapprocher les PVC et vérifier la restauration des volumes de " + env["name"])
        if env["managed"] and mode not in ("repositories", "deployments"):
            issue("missing", "managed", "Rapprocher les Applications déjà gérées des déploiements Console de " + env["name"])
        try:
            quota_issues = quota_checks(quotas)
        except ImportError:
            quota_issues = ["Installer la bibliothèque Python kubernetes pour lire les quantités."]
        for message in quota_issues:
            severity = "assisted" if message.startswith(("Quota atteint", "Capacité insuffisante")) else "missing"
            issue(severity, "quota", env["name"] + " · " + message)
        for current in env["direct"]:
            app = apps[current]
            report = dict(name=current, appProject=app["appProject"], sources=app["sources"],
                          policy=app["policy"], resources=app["resources"])
            reports.append(report)
            console_match, config = reconcile(project, app, mode) if scoped else ("unknown", "unknown")
            decision = dict(snapshot["counterparts"][current], console=console_match, consoleMode=mode, configuration=config)
            report["counterpart"] = decision
            if mode == "repositories":
                decision["action"] += " Vérifier la reprise de tous les dépôts infra de la zone avant le premier déploiement."
            if decision["console"] == "existing":
                decision["action"] = "Déploiement Console repéré pour ce dépôt et cet environnement. Vérifier son périmètre."
                issue("missing", "existing-deployment", decision["action"])
            if decision["category"] != "candidate":
                issue("missing", "match-" + decision["category"], decision["action"])
            for other, keys in decision["overlaps"].items():
                issue("missing", "ownership", f"{len(keys)} identités communes avec {other}. Vérifier le suivi réel avant tout retrait.")
            if app["appProject"] not in snapshot["appProjects"]:
                issue("missing", "project", "Confirmer l’AppProject actuel et ses permissions.")
            if app["health"] != "Healthy" or app["sync"] != "Synced":
                issue("missing", "health", "Confirmer l’état initial et résoudre les écarts Argo CD.")
            if (not record or app["labels"].get("environment.id") != record.get("id")
                    or app["cluster"] != record.get("cluster") or app["destination"] != record.get("namespace", app["destination"])):
                issue("missing", "environment", "Vérifier l’identifiant et la destination de l’environnement Console.")
            report["mapping"] = source_mapping(app, project, issue)
            entry = evidence.get("applications", {}).get(current, {})
            compare(app, entry, report, issue, simulations.get(current), originals.get(current))
            if report.get("target") and report["targetAppProject"] not in snapshot["appProjects"]:
                issue("missing", "missing-target-project", "Vérifier la présence de l’AppProject cible.")
            if report.get("target") and not any(
                edge["source"] in {"Application/" + root for root in env["roots"]}
                and edge["relation"] == "manages" and edge["target"] == "AppProject/" + str(report["targetAppProject"])
                for edge in dependencies
            ):
                issue("missing", "target-project", "Confirmer le rattachement de l’AppProject cible à la racine.")
            if report.get("target") in apps:
                issue("blocked", "collision", "Le nom cible existe déjà dans Argo CD.")
            if report["mapping"]:
                src = report["mapping"]
                ids = [pid, record.get("id"), src["repositoryId"]]
                if src["useExternalValues"]:
                    ids.append(src["externalValuesRef"]["repositoryId"])
                name = entry.get("deploymentName") or app["labels"].get("repository", "")
                if not all(map(valid_id, ids)) or not re.fullmatch("[a-z0-9]{2,11}", name):
                    issue("missing", "schema", "Valider les UUID et un nom de déploiement de 2 à 11 caractères alphanumériques minuscules.")
                if not isinstance(record.get("autosync"), bool) or record["autosync"] != app["policy"]["automated"]:
                    issue("assisted", "autosync", "Aligner la synchronisation automatique avec celle de l’environnement.")
                drafts.append(dict(name=name, projectId=pid, environmentId=record.get("id"),
                                   autosync=record.get("autosync"), deploymentSources=[src]))
    current = None
    targets = [r["target"] for r in reports if r.get("target")]
    if len(set(targets)) != len(targets) or len({(d["environmentId"], d["name"]) for d in drafts}) != len(drafts):
        issue("blocked", "duplicate", "Plusieurs déploiements ou Applications auraient le même nom.")
    levels = {f["level"] for f in findings}
    plan["classification"] = ("blocked" if "blocked" in levels else "assisted" if "assisted" in levels
                              else "undetermined" if levels else "automatable")
    if not findings and len(drafts) == len(reports):
        plan["proposals"] = drafts
    return plan

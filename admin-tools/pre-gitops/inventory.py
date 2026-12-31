#!/usr/bin/env python3
"""Lister les Applications Argo CD pré-GitOps par projet Console, en lecture seule."""

import argparse
import hmac
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from uuid import UUID

TRACKING = "argocd.argoproj.io/tracking-id"


def compress_uuid(value):
    """Console generateNamespaceName uses short-uuid base36 without padding."""
    number = UUID(value).int
    result = ""
    while number:
        number, digit = divmod(number, 36)
        result = "0123456789abcdefghijklmnopqrstuvwxyz"[digit] + result
    return result or "0"


def infrastructure_index(items):
    index = defaultdict(list)
    for app in items:
        if app.get("kind") != "Application":
            continue
        labels = app["metadata"].get("labels") or {}
        project = labels.get("dso/project.id")
        env = labels.get("dso/environment")
        if labels.get("dso/type") == "infrastructure" and project and env:
            index[project, env].append(app)
    return index


def namespace_check(labels, destination, matches):
    project_id = labels.get("dso/project.id")
    env_id = labels.get("dso/environment.id")
    env = labels.get("dso/environment")
    actual = destination.get("namespace")
    infra_ns = None
    infra = "missing"
    if len(matches) > 1:
        infra = "ambiguous"
    elif matches:
        app = matches[0]
        other = app.get("spec", {}).get("destination", {})
        other_id = app["metadata"]["labels"].get("dso/environment.id")
        infra_ns = other.get("namespace")
        if env_id and other_id and env_id != other_id:
            infra = "idMismatch"
        elif not destination.get("name") or not other.get("name"):
            infra = "unknownCluster"
        elif destination["name"] != other["name"]:
            infra = "differentCluster"
        else:
            env_id = env_id or other_id
            if not infra_ns or not actual:
                infra = "unknownNamespace"
            elif actual != infra_ns:
                infra = "differentNamespace"
            else:
                resources = (app.get("status") or {}).get("resources") or []
                synced = any(r.get("kind") == "Namespace" and r.get("name") == actual
                             and r.get("status") == "Synced" for r in resources)
                infra = "synced" if synced else "sameDestination"

    expected = None
    if project_id and env_id:
        try:
            expected = compress_uuid(env_id) + "--" + compress_uuid(project_id)
        except ValueError:
            pass
    naming = "unknown"
    if actual and expected:
        naming = "conformant" if actual == expected else "mismatch"
    if actual and env and naming != "conformant":
        # Before Console removed organizations: <org>-<project>-<env>-<hash>.
        suffix = hmac.digest(b"", env.encode(), "sha256").hex()[:4]
        for project in (labels.get("dso/project"), labels.get("dso/project.slug")):
            if project and actual.endswith(f"-{project}-{env}-{suffix}"):
                naming = "legacy"
    return dict(naming=naming, expected=expected, infrastructure=infra, infrastructureNamespace=infra_ns)


class Dependencies:
    """Argo CD relationships within one control-plane namespace."""

    def __init__(self, items):
        self.outgoing = defaultdict(lambda: defaultdict(set))
        self.roots = set()
        namespaces = {item["metadata"].get("namespace") for item in items
                      if item.get("kind") in ("Application", "AppProject")}
        if len(namespaces) > 1:
            raise ValueError("Un seul namespace Argo CD par inventaire")
        self.by_project = defaultdict(set)
        self.parents = defaultdict(set)
        self.users = defaultdict(set)
        self.present = set()
        for item in items:
            kind = item.get("kind")
            if kind not in ("Application", "AppProject"):
                continue
            meta = item["metadata"]
            name = meta["name"]
            node = f"{kind}/{name}"
            self.present.add(node)
            namespace = meta.get("namespace")
            for owner in meta.get("ownerReferences") or []:
                if owner.get("kind") in ("ApplicationSet", "Application"):
                    self.add(f"{owner['kind']}/{owner['name']}", "owns", node, "ownerReferences")
            tracking = (meta.get("annotations") or {}).get(TRACKING) or ""
            parent, _, resource = tracking.partition(":")
            if parent and resource == f"argoproj.io/{kind}:{namespace}/{name}":
                self.add("Application/" + parent, "manages", node, "tracking-id")
            if kind != "Application":
                continue
            labels = meta.get("labels") or {}
            if labels.get("dso/type") == "root":
                self.roots.add(node)
            if labels.get("dso/project.id"):
                self.by_project[labels["dso/project.id"]].add(node)
            spec = item.get("spec", {})
            if spec.get("project"):
                project = "AppProject/" + spec["project"]
                self.add(node, "uses", project, "spec.project")
                self.users[project].add(node)
            # A resource on a workload cluster may have the same name as a local one.
            destination = spec.get("destination", {})
            if not (destination.get("server") == "https://kubernetes.default.svc"
                    or destination.get("name") == "in-cluster"):
                continue
            for child in (item.get("status") or {}).get("resources") or []:
                if (child.get("kind") not in ("Application", "AppProject")
                        or child.get("group", "argoproj.io") != "argoproj.io"
                        or (child.get("namespace") or destination.get("namespace")) != namespace):
                    continue
                target = f"{child['kind']}/{child['name']}"
                self.add(node, "manages", target, "status.resources")

        self.identify_roots(items)

    def identify_roots(self, items):
        for item in items:
            if item.get("kind") != "Application":
                continue
            spec = item.get("spec", {})
            node = "Application/" + item["metadata"]["name"]
            sources = spec.get("sources") or [spec.get("source") or {}]
            if (spec.get("project") == "dso-project" and "ApplicationSet/dso-appset" in self.parents[node]
                    and any(s.get("path") == "charts/dso-env" for s in sources)):
                self.roots.add(node)

    def add(self, source, relation, target, evidence):
        self.outgoing[source][relation, target].add(evidence)
        if relation != "uses":
            self.parents[target].add(source)

    def related(self, group):
        nodes = self.by_project[group["projectId"]].copy()
        for row in group["applications"]:
            nodes.add("Application/" + row["application"])
            if row["appProject"]:
                nodes.update(self.users["AppProject/" + row["appProject"]])
        # Follow parents, but only expand children of project Applications and their roots.
        expand = nodes.copy()
        pending = list(nodes)
        while pending:
            node = pending.pop()
            adjacent = self.parents[node].copy()
            for relation, target in self.outgoing[node]:
                if relation == "uses" or node in expand or node in self.roots:
                    adjacent.add(target)
            pending.extend(adjacent - nodes)
            nodes.update(adjacent)

        return [
            dict(source=node, relation=relation, target=target, evidence=sorted(evidence),
                 sourceListed=node in self.present, targetListed=target in self.present)
            for node in sorted(nodes)
            for (relation, target), evidence in sorted(self.outgoing[node].items())
            if target in nodes
        ]


def inventory(items, dependencies=False, *, graph=None):
    graph = graph or Dependencies(items)
    infrastructure = infrastructure_index(items)
    groups = {}
    review = []
    for app in items:
        if app.get("kind") != "Application":
            continue
        meta = app["metadata"]
        labels = meta.get("labels") or {}
        annotations = meta.get("annotations") or {}
        kind = labels.get("dso/type")
        if kind in ("root", "infrastructure", "app") or meta.get("ownerReferences") or annotations.get(TRACKING):
            continue

        project_id = labels.get("dso/project.id")
        slug = labels.get("dso/project.slug")
        project = labels.get("dso/project")
        env = labels.get("dso/environment")
        repo = labels.get("dso/repository")
        managed = labels.get("app.kubernetes.io/managed-by") == "dso-console"
        if not managed and not ((project_id or slug or project) and (repo or labels.get("dso/repository.id"))):
            continue

        destination = app.get("spec", {}).get("destination", {})
        row = dict(application=meta["name"], environment=env, repository=repo,
                   cluster=destination.get("name"), namespace=destination.get("namespace"))
        row["appProject"] = app.get("spec", {}).get("project")
        row["namespaceCheck"] = namespace_check(labels, destination, infrastructure.get((project_id, env), []))
        reasons = []
        parents = sorted(graph.parents.get("Application/" + meta["name"], ()))
        if parents:
            reasons.append("parent Argo CD à vérifier " + ", ".join(parents))
        if not managed:
            reasons.append("gestion par dso-console non confirmée")
        organization = labels.get("dso/organization")
        if not ((project_id or (organization and project)) and (slug or project) and env and repo):
            reasons.append("labels Console incomplets")
        if kind:
            reasons.append("type inconnu")
        if meta.get("deletionTimestamp"):
            reasons.append("suppression en cours")
        if reasons:
            review.append(dict(row, project=slug or project, projectId=project_id, reasons=reasons))
            continue

        key = project_id or (organization, project)
        group = groups.setdefault(key, dict(projectId=project_id, project=project, slug=slug,
                                            organization=organization, applications=[]))
        if slug and not group["slug"]:
            group["slug"] = slug
        group["applications"].append(row)

    for group in groups.values():
        if dependencies:
            group["dependencies"] = graph.related(group)
        group["applications"].sort(key=lambda row: (row["environment"], row["application"]))
    projects = sorted(groups.values(), key=lambda g: (g["slug"] or g["project"], g["projectId"] or g["organization"]))
    return dict(projects=projects, review=sorted(review, key=lambda row: row["application"]))


def namespace_summary(app):
    check = app["namespaceCheck"]
    naming = {"conformant": "conforme", "legacy": "historique", "mismatch": "divergent",
              "unknown": "indéterminé"}[check["naming"]]
    infra = {
        "missing": "non trouvée", "ambiguous": "ambiguë", "idMismatch": "identifiants incompatibles",
        "differentCluster": "autre cluster", "unknownCluster": "cluster inconnu",
        "unknownNamespace": "namespace inconnu", "differentNamespace": "autre namespace",
        "sameDestination": "même destination", "synced": "Namespace synchronisé",
    }[check["infrastructure"]]
    if check["infrastructureNamespace"] and check["infrastructureNamespace"] != app["namespace"]:
        infra += " " + check["infrastructureNamespace"]
    if check["expected"] and check["expected"] != app["namespace"]:
        naming += " (attendu " + check["expected"] + ")"
    return f"nom {naming} | infra GitOps {infra}"


def display(result):
    projects = result["projects"]
    total = sum(len(p["applications"]) for p in projects)
    print(f"Pré-GitOps | {len(projects)} projet(s) | {total} Application(s) à migrer")
    for group in projects:
        identifier = group["projectId"] or "organisation " + group["organization"]
        print(f"\n{group['slug'] or group['project']}  [{identifier}]")
        for app in group["applications"]:
            print(f"  {app['environment']}  {app['repository']}  {app['application']}"
                  f"  → {app['cluster'] or '?'}/{app['namespace'] or '?'}  | {namespace_summary(app)}")
        if group.get("dependencies"):
            print("  Dépendances Argo CD")
            verbs = {"owns": "possède", "manages": "gère", "uses": "utilise"}
            for edge in group["dependencies"]:
                evidence = ", ".join(edge["evidence"])
                missing = "" if edge["targetListed"] else " (cible hors inventaire)"
                if not edge["sourceListed"] and edge["source"].startswith("Application/"):
                    missing += " (parent hors inventaire)"
                print(f"    {edge['source']} {verbs[edge['relation']]} {edge['target']}{missing} [{evidence}]")
    if result["review"]:
        print("\nÀ vérifier, hors décompte")
        for app in result["review"]:
            print(f"  {app['project'] or '?'}  {app['application']}  ({', '.join(app['reasons'])})  | {namespace_summary(app)}")


def report_projects(items, graph, candidates):
    """Keep deployment environments even when they have no direct Applications."""
    direct = {row["application"] for g in candidates["projects"] for row in g["applications"]}
    apps = {a["metadata"]["name"]: a for a in items if a.get("kind") == "Application"}
    projects = {}
    other = set(apps)
    for name, app in sorted(apps.items()):
        labels = app["metadata"].get("labels") or {}
        kind = labels.get("dso/type")
        project_id = labels.get("dso/project.id")
        env = labels.get("dso/environment")
        project = labels.get("dso/project.slug") or labels.get("dso/project")
        spec = app.get("spec", {})
        parents = graph.parents["Application/" + name] & graph.roots
        if name in direct:
            role = "direct"
        elif kind in ("infrastructure", "app"):
            role = kind
        elif parents and not kind:
            # Early dso-env versions did not set dso/type on the children.
            role = "infrastructure" if (spec.get("project") or "").endswith("-env") else "app"
        else:
            continue
        if not (env and project and (project_id or labels.get("dso/organization"))):
            continue
        key = project_id or (labels["dso/organization"], project)
        title = project if project_id else "/".join(key)
        group = projects.setdefault(key, dict(name=title, projectId=project_id, environments={}))
        row = group["environments"].setdefault(env, dict(roots=set(), direct=[], app=[], infrastructure=[]))
        row[role].append(name)
        row["roots"].update(p.removeprefix("Application/") for p in parents)
        other.discard(name)

    for group in projects.values():
        roles = set()
        for row in group["environments"].values():
            other.difference_update(row["roots"])
            roles.update(role for role in ("direct", "app", "infrastructure") if row[role])
            infra = [apps[n] for n in row["infrastructure"]]
            row["destinations"] = []
            seen = set()
            for name in row["infrastructure"] + row["app"] + row["direct"]:
                app = apps[name]
                dest = app["spec"].get("destination", {})
                labels = app["metadata"]["labels"]
                check = namespace_check(labels, dest, infra)
                cluster, ns = dest.get("name"), dest.get("namespace")
                identity = (cluster, ns, check["expected"])
                if identity in seen:
                    continue
                seen.add(identity)
                matches = [r for a in infra if a["spec"].get("destination") == dest
                           for r in (a.get("status") or {}).get("resources") or []
                           if r.get("kind") == "Namespace" and r.get("name") == ns]
                sync = matches[0].get("status") if len(matches) == 1 else None
                row["destinations"].append(dict(cluster=cluster, namespace=ns, naming=check["naming"],
                                                expected=check["expected"], sync=sync or "Not reported",
                                                phase="Not checked", labels=labels, owners=row["infrastructure"]))
        if "direct" in roles:
            group["kind"] = "Mixed" if len(roles) > 1 else "Fully legacy"
        else:
            group["kind"] = "GitOps workloads" if "app" in roles else "Infrastructure only"
    return sorted(projects.values(), key=lambda g: (g["kind"] not in ("Mixed", "Fully legacy"), g["name"])), sorted(other)


def verify_namespaces(projects, checks):
    """Only contact destinations explicitly mapped by the operator."""
    for cluster, path in checks.items():
        destinations = [d for g in projects for row in g["environments"].values()
                        for d in row["destinations"] if d["cluster"] == cluster and d["namespace"]]
        names = sorted({d["namespace"] for d in destinations})
        if not names:
            print(f"Aucun namespace à vérifier pour {cluster}.", file=sys.stderr)
            continue
        if any(not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", n) for n in names):
            raise ValueError
        found = {}
        for start in range(0, len(names), 100):
            cmd = ["kubectl", f"--kubeconfig={path}", "get", "namespace", *names[start:start + 100],
                   "--ignore-not-found", "-o=json"]
            raw = subprocess.check_output(cmd)
            if raw.strip():
                data = json.loads(raw)
                for obj in data.get("items", [data]):
                    found[obj["metadata"]["name"]] = obj
        for d in destinations:
            obj = found.get(d["namespace"])
            if not obj:
                d["phase"] = "Not found"
                continue
            d["phase"] = obj.get("status", {}).get("phase", "Unknown")
            meta = obj["metadata"]
            labels = meta.get("labels") or {}
            ids = ("dso/project.id", "dso/environment.id")
            if not all(labels.get(k) and labels[k] == d["labels"].get(k) for k in ids):
                d["phase"] += " · check IDs"
            tracking = (meta.get("annotations") or {}).get(TRACKING) or ""
            if d["owners"] and tracking.partition(":")[0] not in d["owners"]:
                d["phase"] += " · check tracking"


def replay(data):
    """Regroup a v1 snapshot using original direct candidates and relationship evidence."""
    from counterparts import enrich
    from snapshot import SCHEMA, project_rows
    if data.get("schema") != SCHEMA:
        raise ValueError
    items = []
    for app in data["applications"].values():
        meta = dict(name=app["name"], namespace=app["namespace"],
                    labels={"dso/" + k: v for k, v in app["labels"].items()})
        spec = dict(project=app["appProject"], sources=app["sources"],
                    destination=dict(name=app["cluster"], namespace=app["destination"]))
        items.append(dict(kind="Application", metadata=meta, spec=spec,
                          status=dict(sync=app["sync"], resources=app["resources"])))
    items.extend(dict(kind="AppProject", metadata=dict(name=n, namespace=data["namespace"]))
                 for n in data["appProjects"])
    graph = Dependencies(items)
    for edge in data["dependencies"]:
        for evidence in edge["evidence"]:
            graph.add(edge["source"], edge["relation"], edge["target"], evidence)
    graph.identify_roots(items)
    direct = [{"application": n} for g in data["projects"] for e in g["environments"] for n in e["direct"]]
    groups, other = report_projects(items, graph, {"projects": [{"applications": direct}]})
    phases = {(g["projectId"], e["name"], d["cluster"], d["namespace"]): d["phase"]
              for g in data["projects"] for e in g["environments"] for d in e["destinations"]}
    for group in groups:
        for env, row in group["environments"].items():
            for d in row["destinations"]:
                d["phase"] = phases.get((group["projectId"], env, d["cluster"], d["namespace"]), "Not checked")
    data.update(projects=project_rows(groups), other=other)
    enrich(data)
    return items, graph, groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-n", "--namespace", default="dso-argocd", help="Namespace Argo CD (dso-argocd)")
    parser.add_argument("--context", help="Contexte kubectl à utiliser sans changer le contexte courant")
    parser.add_argument("--kubeconfig", help="Fichier de configuration kubectl")
    parser.add_argument("-l", "--selector", help="Filtre de labels Kubernetes facultatif")
    parser.add_argument("--dependencies", action="store_true", help="Inclure les liens Argo CD et lire les AppProjects")
    parser.add_argument("--export", type=Path, metavar="INVENTAIRE.json", help="Export versionné pour analyse-migration.py")
    parser.add_argument("--zone", help="Zone Argo CD de cet export")
    version = parser.add_mutually_exclusive_group()
    version.add_argument("--console-namespace", help="Lire la version du Deployment dso-cpn-console-backend")
    version.add_argument("--console-version", help="Version du backend Console déployé")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--html", type=Path, metavar="RAPPORT.html",
                        help="Rapport interactif autonome avec les dépendances et tous les projets")
    parser.add_argument("--verify-namespaces", action="append", default=[], metavar="CLUSTER=KUBECONFIG",
                        help="Vérifier les namespaces sur ce cluster de destination (répétable avec --html ou --export)")
    output.add_argument("--json", action="store_true", help="Sortie JSON")
    parser.add_argument("--from-export", type=Path, help="Recalculer le rapport depuis un export v1 sans kubectl")
    parser.add_argument("--stdin", action="store_true", help="Lire une liste JSON sur stdin sans lancer kubectl")
    args = parser.parse_args()
    full = args.html or args.export
    if args.export and (args.export.suffix.lower() != ".json" or args.json):
        parser.error("--export attend un fichier .json et remplace --json.")
    if args.console_namespace and (args.stdin or not args.export):
        parser.error("--console-namespace exige --export avec kubectl.")
    checks = {}
    for pair in args.verify_namespaces:
        cluster, _, path = pair.partition("=")
        if not full or args.stdin or not cluster or not path or cluster in checks:
            parser.error("--verify-namespaces exige --html ou --export et un CLUSTER=KUBECONFIG unique, sans --stdin.")
        checks[cluster] = path
    if args.html and args.html.suffix.lower() != ".html":
        parser.error("Le rapport doit porter l’extension .html.")
    context = args.context
    try:
        if args.from_export:
            if (not full or args.stdin or checks or args.context or args.kubeconfig or args.selector
                    or args.zone or args.console_namespace or args.console_version):
                parser.error("--from-export exige --html ou --export sans option de collecte.")
            if args.export and args.export.resolve() == args.from_export.resolve():
                parser.error("Choisir un nouveau fichier pour préserver la source.")
            from snapshot import dump
            data = json.loads(args.from_export.read_text(encoding="utf-8"))
            items, graph, projects = replay(data)
            if args.export:
                dump(args.export, data)
                print(args.export)
            if args.html:
                from inventory_report import write_report
                write_report(args.html, data["context"] or "Offline export", data["namespace"], data["selector"],
                             graph, projects, data["other"], data["review"], items, data)
                print(args.html)
            return
        if args.stdin:
            if args.context or args.kubeconfig or args.selector:
                parser.error("--stdin ne prend pas d'options de connexion ou de filtrage.")
            data = json.load(sys.stdin)
        else:
            resources = "applications.argoproj.io"
            if full and not context:
                config = [f"--kubeconfig={args.kubeconfig}"] if args.kubeconfig else []
                context = subprocess.check_output(["kubectl", *config, "config", "current-context"], text=True).strip()
                args.context = context
            if args.dependencies or full:
                resources += ",appprojects.argoproj.io"
            cmd = ["kubectl", "get", resources, f"--namespace={args.namespace}", "-o=json"]
            for flag in ("context", "kubeconfig", "selector"):
                if value := getattr(args, flag):
                    cmd.append(f"--{flag}={value}")
            data = json.loads(subprocess.check_output(cmd))
            if args.console_namespace:
                query = ["kubectl", "get", "deployment", "dso-cpn-console-backend",
                         f"--namespace={args.console_namespace}", f"--context={context}",
                         '-o=jsonpath={.metadata.labels.app\\.kubernetes\\.io/version}']
                if args.kubeconfig:
                    query.append(f"--kubeconfig={args.kubeconfig}")
                args.console_version = subprocess.check_output(query, text=True).strip() or None
        if not isinstance(data["items"], list):
            raise ValueError
        if full:
            items = data["items"]
            graph = Dependencies(items)
            candidates = inventory(items, graph=graph)
            projects, other = report_projects(items, graph, candidates)
            verify_namespaces(projects, checks)
            namespace = next((a["metadata"]["namespace"] for a in items if a["metadata"].get("namespace")),
                             args.namespace)
            from snapshot import dump, snapshot
            export = snapshot(items, graph, projects, other, candidates["review"], context,
                              namespace, args.selector, args.zone, args.console_version)
            if args.export:
                dump(args.export, export)
                print(args.export)
            if not args.html:
                return
            from inventory_report import write_report
            write_report(args.html, context or "Offline export", namespace, args.selector,
                         graph, projects, other, candidates["review"], items, export)
            print(args.html)
            return
        result = inventory(data["items"], args.dependencies)
    except subprocess.CalledProcessError:
        parser.exit(1, "Échec de kubectl. Vérifier la connexion et les droits de lecture.\n")
    except OSError as error:
        if full:
            parser.exit(1, f"Erreur de lecture ou d’écriture du rapport ({error.strerror}).\n")
        parser.exit(1, "Impossible de lancer kubectl ou de lire l'entrée.\n")
    except (ValueError, KeyError, TypeError, AttributeError):
        parser.exit(1, "Liste d'Applications JSON invalide.\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        display(result)


if __name__ == "__main__":
    main()

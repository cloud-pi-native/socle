#!/usr/bin/env python3
"""Exporter les paramètres de déploiement Console d’une zone en lecture seule."""

import argparse
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

from snapshot import dump, repository_key


def run(cmd, sql=""):
    result = subprocess.run(cmd, input=sql, capture_output=True, encoding="utf-8", timeout=60)
    if result.returncode:
        # Never echo connection diagnostics or row contents.
        if sql:
            raise ValueError("Échec psql. Vérifier la connexion, les droits SELECT et le schéma Console.")
        raise ValueError("Échec kubectl. Vérifier le contexte, le namespace et les droits de lecture des pods.")
    return result.stdout


def filter_paths(record):
    # Refuse URLs with embedded credentials and arbitrary inline configuration.
    for key in ("path", "deployPath", "targetRevision", "deployRevision", "helmValuesFiles", "ref"):
        value = record.get(key)
        if value and not re.fullmatch(r"[a-zA-Z0-9_./$+@~, *-]+", value.replace("<env>", "env")):
            record[key] = None
            record["redacted"] = True


def extract(args):
    cmd = []
    if not args.local:
        kube = ["kubectl", "-n", args.namespace]
        if args.kubeconfig:
            kube += ["--kubeconfig", args.kubeconfig]
        if args.context:
            kube += ["--context", args.context]
        pod = args.pod
        if not pod:
            pods = run(kube + ["get", "pods", "-l", f"cnpg.io/cluster={args.cluster},role=primary",
                               "-o", "jsonpath={.items[*].metadata.name}"]).split()
            if len(pods) != 1:
                raise ValueError("Primaire CNPG absent ou ambigu. Vérifier --cluster ou préciser --pod.")
            pod = pods[0]
        cmd = kube + ["exec", "-i", pod, "-c", "postgres", "--"]
    cmd += ["psql", "-X", "-w", "-qAt", "-v", "ON_ERROR_STOP=1", "-d", args.database]
    if not args.local:
        cmd += ["-U", "postgres"]
    for key, value in (("zone", args.zone), ("project", args.project), ("argo", args.argo_namespace)):
        cmd += ["-v", f"{key}={value}"]
    sql = Path(__file__).with_name("console.psql").read_text(encoding="utf-8")
    rows = run(cmd + ["-f", "-"], sql)
    projects = [json.loads(line) for line in rows.split("\n") if line.strip()]
    if not projects or (args.project and len(projects) != 1):
        raise ValueError("Aucun environnement dans la zone ou projet ambigu. Vérifier --zone et --project.")
    for p in projects:
        if (p["zone"] != args.zone or p["argoNamespace"] != args.argo_namespace or
                (args.project and args.project not in (p["slug"], p["id"])) or not p["environments"]
                or not isinstance(p["deployments"], list)):
            raise ValueError("Périmètre Console incohérent.")
        for deployment in p["deployments"]:
            for source in deployment["deploymentSources"]:
                filter_paths(source)
                for file in source["valueSources"]:
                    filter_paths(file)
        for repo in p["repositories"]:
            filter_paths(repo)
            if args.gitlab_group_root:
                url = f"{args.gitlab_group_root.rstrip('/')}/{p['slug']}/{repo['internalRepoName']}.git"
                repo["repositoryKey"] = repository_key(url)
    return dict(schema="socle.console/v1", zone=args.zone, argoNamespace=args.argo_namespace,
                capturedAt=projects[0]["capturedAt"], projects=projects)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zone", required=True)
    parser.add_argument("--project", default="", help="Slug ou UUID. Par défaut, toute la zone.")
    parser.add_argument("--argo-namespace", default="dso-argocd")
    parser.add_argument("--gitlab-group-root", help="URL publique du groupe parent des projets, sans identifiants")
    parser.add_argument("--output", type=Path, default=Path("console.json"))
    parser.add_argument("--database", default="dso-console-db")
    parser.add_argument("--local", action="store_true", help="Utiliser psql local avec les paramètres libpq")
    parser.add_argument("--context")
    parser.add_argument("--kubeconfig")
    parser.add_argument("--namespace", "-n", default="dso-console")
    parser.add_argument("--cluster", default="pg-cluster-console")
    parser.add_argument("--pod")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choisir un nouveau fichier de sortie.")
    if args.local and (args.context or args.kubeconfig or args.pod):
        parser.error("Les options kubectl sont incompatibles avec --local.")
    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", args.database):
        parser.error("Indiquer uniquement le nom de la base.")
    try:
        if args.gitlab_group_root:
            url = urlsplit(args.gitlab_group_root)
            if url.scheme not in ("http", "https") or not url.hostname or url.username is not None or url.query or url.fragment:
                parser.error("URL GitLab publique attendue, sans identifiants ni paramètres.")
        result = extract(args)
        dump(args.output, result)
    except (OSError, subprocess.TimeoutExpired, KeyError, TypeError, json.JSONDecodeError, UnicodeError):
        parser.error("Export impossible. Vérifier les outils, les délais, la sortie psql et les droits locaux.")
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{len(result['projects'])} projet(s) · zone {args.zone} · {args.output}")


if __name__ == "__main__":
    main()

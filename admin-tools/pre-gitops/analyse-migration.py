#!/usr/bin/env python3
"""Évaluer hors ligne les projets d'une zone à partir de l'export de inventory.py."""

import argparse
import json
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from feasibility import assess
from console_mode import MODES, STATES
from inventory import replay
from counterparts import LABELS, decision_report
from snapshot import SCHEMA, dump, save

LABEL = {"no-direct-app": "Aucune Application directe détectée", "blocked": "Bloqué",
         "assisted": "Accompagnement requis", "undetermined": "À documenter", "automatable": "Automatisable"}


def read(path):
    if not path:
        return {}
    if str(path) == "-":
        return json.load(sys.stdin)
    return json.loads(path.read_text(encoding="utf-8"))


def resource_evidence(evidence, env_id, data, groups, apps):
    """Import one namespace-scoped kubectl get resourcequota,pvc -o json."""
    destinations = {(apps[n]["cluster"], apps[n]["destination"]) for g in groups for e in g["environments"]
                    for n in e["direct"] + e["infrastructure"] if apps[n]["labels"].get("environment.id") == env_id}
    if len(destinations) != 1:
        raise ValueError
    _, namespace = destinations.pop()
    claims, quotas = [], []
    for item in data["items"]:
        meta = item["metadata"]
        if not namespace or meta["namespace"] != namespace:
            raise ValueError
        if item["kind"] == "PersistentVolumeClaim":
            claims.append(dict(name=meta["name"], uid=meta.get("uid"), volume=item["spec"].get("volumeName")))
        elif item["kind"] == "ResourceQuota":
            status = item.get("status", {})
            extra = evidence.get("extra", {}).get(env_id, {}).get(meta["name"], {})
            quotas.append(dict(hard=status.get("hard", {}), used=status.get("used", {}), extra=extra))
        else:
            raise ValueError
    for key, values in (("claims", claims), ("quotas", quotas)):
        if env_id in evidence.setdefault(key, {}):
            raise ValueError
        evidence[key][env_id] = values


def console_details(plan):
    yield MODES[plan["consoleMode"]]
    if plan["deploymentCount"] is not None:
        yield f"{plan['deploymentCount']} déploiement(s) dans la zone · export Console {plan['consoleCapturedAt'] or 'non daté'}"
    if plan["consoleMode"] == "repositories":
        yield "Le premier déploiement remplace la génération par dépôt dans toute la zone du projet. Vérifier chaque environnement."
    for app in plan["managedApplications"]:
        yield f"GitOps · {app['application']} · {STATES[app['configuration']]}"


def procedure(plan):
    lines = [f"# {plan['project']} · {LABEL[plan['classification']]}", "",
             f"Zone {plan['zone'] or 'à identifier'} · Console {plan['consoleVersion'] or 'inconnue'} · "
             + (", ".join(plan["chartRevisions"]) or "versions des charts à confirmer"), "",
             "Analyse en lecture seule. Aucune stratégie retenue. Aucune bascule autorisée.", "",
             "## Console", "", *["- " + line for line in console_details(plan)], "", "## Périmètre", ""]
    for env in plan["environments"]:
        lines.append(f"- {env['name']} · " + ", ".join(env["direct"] + env["managed"] + env["infrastructure"]))
        for d in env["destinations"]:
            lines.append(f"  - {d['cluster']}/{d['namespace']} · {d['naming']} · {d['phase']}")
    for env, claims in plan.get("namespaceEvidence", {}).items():
        lines.append(f"- PVC à rapprocher dans {env} · " + ", ".join(c["name"] for c in claims))
    if not plan["applications"]:
        return "\n".join(lines) + "\n"
    lines += ["", "## Travaux avant décision", "",
              "Traiter ensemble les environnements de la zone. La première création de déploiement "
              "déclenche la réconciliation. Ne pas importer les propositions une par une.", ""]
    for f in plan["findings"]:
        lines.append(f"- [ ] {f['application'] or 'Zone'} · {f['message']}")
    for app in plan["applications"]:
        lines += ["", "## " + app["name"], "", f"AppProject actuel `{app['appProject']}`.", ""]
        match = app["counterpart"]
        lines += [LABELS[match["category"]] + ". " + match["action"], ""]
        for peer in match["matches"]:
            lines.append(f"- GitOps `{peer['name']}` · {peer['sync']} · {peer['shared']} identités communes.")
        for other, shared in match["overlaps"].items():
            lines.append(f"- Vérifier le suivi des {len(shared)} ressources communes avec `{other}`.")
        if app.get("mapping"):
            lines.append(f"Dépôt Console `{app['mapping']['repositoryId']}` · chemin `{app['mapping']['path']}`.")
        for key, title in (("comparison", "Cible"), ("fullnameOverrideComparison", "Essai fullnameOverride")):
            if key in app:
                diff = app[key]
                lines.append(f"- {title} · {len(diff['removed'])} disparitions, {len(diff['added'])} créations, "
                             f"{len(diff['changedSelectors'])} sélecteurs modifiés à nom constant.")
                for field in ("removed", "changedSelectors", "storage", "routes"):
                    if diff[field]:
                        lines.append(f"  - {field} · " + ", ".join(diff[field]))
    lines += ["", "## Répétition et retour arrière", "",
              "1. En environnement isolé, sauvegarder les manifests et vérifier la restauration des données témoins.",
              "2. Comparer les rendus complets avant et après transfert du suivi. Contrôler les routes, les UID des volumes et les quotas.",
              "3. Arrêter l’essai si des objets disparaissent, si les contrôles HTTPS échouent ou si les données divergent. "
              "Rétablir le suivi et la configuration de référence puis refaire les contrôles.",
              "4. Faire valider les résultats et le gel des écritures par les équipes projet et Socle avant toute décision."]
    return "\n".join(lines) + "\n"


def write_reports(root, snapshot, plans):
    totals = Counter(p["classification"] for p in plans)
    counts = Counter(code for p in plans for code in {f["code"] for f in p["findings"]})
    overview = dict(schema="socle.feasibility/v1", canApply=False, selectedStrategy=None,
                    context=snapshot["context"], capturedAt=snapshot["capturedAt"], zone=snapshot["zone"],
                    selector=snapshot["selector"], consoleVersion=snapshot["consoleVersion"],
                    counts=totals, projectsByFinding=counts, projects=[], review=snapshot["review"])
    html = ['''<!doctype html><html lang="fr"><meta charset="utf-8"><title>Faisabilité pré-GitOps</title>
<style>body{max-width:1100px;margin:3em auto;padding:0 1em;color:#173248;font:16px/1.5 system-ui}
summary{cursor:pointer;background:#edf3f7;padding:12px}details{margin:8px 0}article{padding:10px;overflow-wrap:anywhere}
a{color:#145c85}input{font:inherit;padding:8px;width:95%}strong{color:#944100}</style>
<h1>Faisabilité pré-GitOps</h1>''',
            escape(f"{snapshot['context'] or 'Export local'} · {snapshot['capturedAt']} · zone {snapshot['zone'] or 'inconnue'}"
                   f" · Console {snapshot['consoleVersion'] or 'inconnue'}"),
            '<p>Analyse en lecture seule. Aucune bascule autorisée.</p>',
            '<p>' + ' · '.join(f'{LABEL[k]} ({v})' for k, v in totals.items()) + '</p>']
    overview["consoleModes"] = Counter(p["consoleMode"] for p in plans)
    html.append("<p>" + " · ".join(f"{MODES[k]} ({v})" for k, v in overview["consoleModes"].items()) + "</p>")
    decisions = [a["counterpart"] for p in plans for a in p["applications"]]
    overview["counterpartCounts"] = decision_report(root, snapshot, decisions)
    html.append('<p><a href="applications.html">Examiner chaque Application et ses correspondances GitOps</a></p>')
    if snapshot["selector"]:
        html.append("<strong>Inventaire filtré. Vérifier la zone complète.</strong>")
    if snapshot["review"]:
        html.append("<h2>Applications à vérifier hors décompte</h2>")
        for r in snapshot["review"]:
            html.append("<p>" + escape(r["application"] + " · " + ", ".join(r["reasons"])) + "</p>")
    html.append('<h2>Nombre de projets par constat</h2>')
    html.append("<ul>")
    for code, count in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])):
        affected = [p["project"] for p in plans if any(f["code"] == code for f in p["findings"])]
        html.append(f"<li>{count} · {escape(code)} · {escape(', '.join(affected))}</li>")
    html.append("</ul>")
    html.append('<input placeholder="Filtrer par projet, Application ou constat" oninput="for(const d of document.querySelectorAll(\'details\'))d.hidden=!d.textContent.toLowerCase().includes(this.value.toLowerCase())">')
    for index, plan in enumerate(plans, 1):
        slug = re.sub("[^A-Za-z0-9._-]", "_", plan["project"])[:90]
        folder = Path("projects") / f"{index:03d}-{slug}"
        directory = root / folder
        directory.mkdir(parents=True)
        summary = {k: plan[k] for k in ("project", "projectId", "classification", "findings", "consoleMode",
                                         "consoleCapturedAt", "deploymentCount", "managedApplications")}
        summary["folder"] = str(folder)
        overview["projects"].append(summary)
        dump(directory / "analysis.json", plan)
        save(directory / "migration-plan.md", procedure(plan))
        dump(directory / "resource-diff.json", {
            a["name"]: {k: a[k] for k in ("comparison", "fullnameOverrideComparison") if k in a}
            for a in plan["applications"]})
        if plan.get("proposals"):
            dump(directory / "proposed-deployments.json", plan["proposals"])
        html.append(f'<details><summary>{escape(plan["project"])} · {LABEL[plan["classification"]]}'
                    f' · {len(plan["applications"])} Application(s) directe(s) · {MODES[plan["consoleMode"]]}</summary><article>')
        html.extend("<p>" + escape(line) + "</p>" for line in console_details(plan))
        for f in plan["findings"]:
            html.append('<p>' + escape(f"{f['application'] or 'Zone'} · {f['code']} · {f['message']}") + '</p>')
        for filename in sorted(directory.iterdir()):
            html.append(f'<a href="{folder}/{filename.name}">{filename.name}</a> &nbsp; ')
        html.append('</article></details>')
    dump(root / "migration-overview.json", overview)
    save(root / "migration-overview.html", "\n".join(html) + "</html>")
    print(" · ".join(f"{LABEL[k]} ({v})" for k, v in totals.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--all", action="store_true")
    scope.add_argument("--project", help="Nom ou identifiant Console")
    parser.add_argument("--output", type=Path, required=True, help="Nouveau répertoire de résultats")
    parser.add_argument("--console", type=Path, help="Export JSON Console de la zone")
    parser.add_argument("--evidence", type=Path, help="Rendus, quotas et validations JSON")
    parser.add_argument("--resources", nargs=2, action="append", default=[], metavar=("ENV_ID", "FICHIER"),
                        help="Liste Kubernetes de PVC et ResourceQuota d’un environnement")
    parser.add_argument("--applications", type=Path, help="Applications originales pour Helm, - pour stdin")
    parser.add_argument("--helm", nargs=3, action="append", default=[], metavar=("APP", "DÉPÔT", "RELEASE"))
    parser.add_argument("--kube-version")
    parser.add_argument("--fullname-override", nargs=2, action="append", default=[], metavar=("APP", "NOM"))
    parser.add_argument("--values-repo", nargs=2, action="append", default=[], metavar=("APP", "DÉPÔT"))
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choisir un nouveau répertoire pour ne pas mélanger deux analyses.")
    try:
        snapshot = read(args.inventory)
        if snapshot.get("schema") != SCHEMA:
            parser.error("Format inconnu. Relancer inventory.py avec --export.")
        replay(snapshot)
        groups = [g for g in snapshot["projects"] if args.all or args.project in (g["projectId"], g["name"])]
        if not args.all and len(groups) != 1:
            parser.error("Projet absent ou ambigu. Vérifier le nom ou l’identifiant.")
        console = read(args.console)
        if isinstance(console, dict):
            if "schema" in console and (console["schema"] != "socle.console/v1" or not snapshot["zone"]
                                        or console.get("zone") != snapshot["zone"]
                                        or console.get("argoNamespace") != snapshot["namespace"]):
                parser.error("Vérifier le format, la zone et le namespace Argo CD de l’export Console.")
            console = console.get("projects", [console] if console else [])
        evidence = read(args.evidence)
        for env_id, filename in args.resources:
            resource_evidence(evidence, env_id, read(Path(filename)), groups, snapshot["applications"])
        originals = read(args.applications)
        originals = originals.get("items", [originals] if originals else [])
        raw = {a["metadata"]["name"]: a for a in originals if a.get("kind") == "Application"}
        if len(raw) != sum(a.get("kind") == "Application" for a in originals):
            parser.error("Plusieurs Applications originales portent le même nom.")
        direct = {n for g in groups for e in g["environments"] for n in e["direct"]}
        simulations = {}
        for name, directory, release in args.helm:
            if name not in direct or name in simulations or not args.kube_version:
                parser.error("Vérifier l’Application directe et --kube-version.")
            if {"current", "target"} & evidence.get("applications", {}).get(name, {}).keys():
                parser.error("Choisir les rendus fournis ou la simulation pour chaque Application.")
            simulations[name] = dict(directory=directory, release=release, kube_version=args.kube_version,
                                     override=None, external=None)
        for entries, field in ((args.fullname_override, "override"), (args.values_repo, "external")):
            for name, value in entries:
                if name not in simulations or simulations[name][field]:
                    parser.error("Option Helm en double ou sans simulation associée.")
                simulations[name][field] = value
        plans = [assess(snapshot, g, console, evidence, simulations, raw) for g in groups]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.output.parent) as temp:
            write_reports(Path(temp), snapshot, plans)
            Path(temp).rename(args.output)
        print(args.output / "migration-overview.html")
    except ImportError:
        parser.error("Le rendu local exige PyYAML. Utiliser les rendus JSON pour travailler sans Helm.")
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError):
        parser.error("Impossible de lire les entrées ou d’écrire le dossier. Vérifier les formats et les droits.")


if __name__ == "__main__":
    main()

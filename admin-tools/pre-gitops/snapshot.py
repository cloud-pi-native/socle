"""Portable, allowlisted Argo CD observations. Never serialize a raw Application."""

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

SCHEMA = "socle.pre-gitops/v1"
INLINE = ("values", "valuesObject", "parameters", "fileParameters")
LABELS = ("project.id", "project.slug", "project", "projet", "organization", "environment",
          "environment.id", "repository", "repository.id", "type", "zone")


def save(path, text):
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as out:
        temporary = Path(out.name)
        try:
            out.write(text)
            out.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def dump(path, value):
    save(path, json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def repository_key(url):
    return hashlib.sha256(url.encode()).hexdigest() if url else None


def identifier(value):
    if isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_./$+@~-]+", value):
        return value
    return None


def source_info(source, revision):
    helm = source.get("helm") or {}
    options = set(helm) - {*INLINE, "releaseName", "valueFiles"}
    extra = set(source) - {"repoURL", "targetRevision", "path", "helm", "ref", "chart"}
    fields = {k: identifier(source.get(k)) for k in ("path", "ref", "chart", "targetRevision")}
    files = [identifier(p) for p in helm.get("valueFiles") or []]
    return dict(**fields, repositoryKey=repository_key(source.get("repoURL")),
                resolvedRevision=identifier(revision), releaseName=identifier(helm.get("releaseName")),
                valueFiles=files, inline=[k for k in INLINE if k in helm],
                unsupported=bool(options or extra or None in files or
                                 any(source.get(k) and not v for k, v in fields.items())))


def application(obj):
    meta = obj["metadata"]
    labels = meta.get("labels") or {}
    spec = obj.get("spec") or {}
    dest = spec.get("destination") or {}
    status = obj.get("status") or {}
    sync = status.get("sync") or {}
    if isinstance(sync, str):
        sync = {"status": sync}
    sources = spec.get("sources") or ([spec["source"]] if spec.get("source") else [])
    revisions = sync.get("revisions") or [sync.get("revision")]
    if len(revisions) != len(sources):
        revisions = [None] * len(sources)
    policy = spec.get("syncPolicy") or {}
    auto = policy.get("automated")
    options = policy.get("syncOptions") or []
    return dict(
        name=meta["name"], namespace=meta.get("namespace"), uid=meta.get("uid"),
        generation=meta.get("generation"), labels={k: labels["dso/" + k] for k in LABELS if "dso/" + k in labels},
        appProject=spec.get("project"), cluster=dest.get("name"), destination=dest.get("namespace"),
        sources=[source_info(s, r) for s, r in zip(sources, revisions)],
        conflictingSources=bool(spec.get("sources") and spec.get("source")),
        policy=dict(automated=auto is not None and auto.get("enabled") is not False,
                    prune=bool((auto or {}).get("prune")), selfHeal=bool((auto or {}).get("selfHeal")),
                    allowEmpty=bool((auto or {}).get("allowEmpty")),
                    syncOptions=[s if re.fullmatch(r"[A-Za-z]+=(true|false|confirm)", s) else "?" for s in options],
                    custom=bool(set(policy) - {"automated", "syncOptions"} or spec.get("ignoreDifferences")),
                    finalizers=sorted(meta.get("finalizers") or [])),
        sync=sync.get("status"), health=(status.get("health") or {}).get("status")
        if isinstance(status.get("health"), dict) else status.get("health"),
        resources=[{k: r.get(k) for k in ("group", "kind", "namespace", "name", "status", "hook")}
                   for r in status.get("resources") or []],
    )


def snapshot(items, graph, projects, other, review, context, namespace, selector, zone, version):
    apps = {}
    app_projects = []
    for item in items:
        if item.get("kind") == "Application":
            app = application(item)
            if app["name"] in apps:
                raise ValueError
            apps[app["name"]] = app
        elif item.get("kind") == "AppProject":
            app_projects.append(item["metadata"]["name"])
    groups = project_rows(projects)
    edges = [dict(source=node, relation=rel, target=target, evidence=sorted(evidence))
             for node in sorted(graph.outgoing)
             for (rel, target), evidence in sorted(graph.outgoing[node].items())]
    from counterparts import enrich
    return enrich(dict(schema=SCHEMA, capturedAt=datetime.now(timezone.utc).isoformat(), context=context,
                namespace=namespace, selector=selector, zone=zone, consoleVersion=version,
                projects=groups, applications=apps, appProjects=sorted(app_projects),
                dependencies=edges, other=other, review=review))


def project_rows(projects):
    groups = []
    for group in projects:
        envs = []
        for env, row in sorted(group["environments"].items()):
            destinations = [{k: v for k, v in d.items() if k != "labels"} for d in row["destinations"]]
            envs.append(dict(name=env, roots=sorted(row["roots"]), direct=row["direct"],
                             managed=row["app"], infrastructure=row["infrastructure"], destinations=destinations))
        groups.append(dict(name=group["name"], projectId=group["projectId"], kind=group["kind"], environments=envs))
    return groups

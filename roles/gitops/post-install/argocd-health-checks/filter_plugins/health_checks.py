"""Decide which project-defined Argo CD health checks are applied.

Input: the labeled ConfigMaps collected on every cluster Argo CD deploys to,
the Applications of the Argo CD namespace and the guardrails. Output: the
content of the ``resource.customizations`` key of argocd-cm and one decision
per ConfigMap (applied / rejected with a reason).
"""

import fnmatch
import re

import yaml

GROUP_RE = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?(\.[a-z0-9]([-a-z0-9]*[a-z0-9])?)+$")
KIND_RE = re.compile(r"^([A-Z][A-Za-z0-9]*|\*)$")
LOCAL_SERVERS = ("https://kubernetes.default.svc", "in-cluster")


class _BlockDumper(yaml.SafeDumper):
    """Dump multi-line strings (the Lua scripts) as readable literal blocks."""


def _str_presenter(dumper, value):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


_BlockDumper.add_representer(str, _str_presenter)


def _project_of(app):
    labels = (app.get("metadata") or {}).get("labels") or {}
    return labels.get("dso/project.slug") or labels.get("dso/projet")


def _app_cluster_matches(app, cluster):
    dest = (app.get("spec") or {}).get("destination") or {}
    if cluster["local"]:
        return dest.get("server") in LOCAL_SERVERS or dest.get("name") in LOCAL_SERVERS
    return dest.get("server") == cluster["server"] or dest.get("name") == cluster["name"]


def _owner(cm, cluster, apps_by_name, argocd_namespace):
    """Return (project, app_name) or raise ValueError with the reason."""
    meta = cm["metadata"]
    tracking = (meta.get("annotations") or {}).get("argocd.argoproj.io/tracking-id")
    if not tracking:
        raise ValueError("ConfigMap non déployée par une Application Argo CD")
    try:
        app_ref, gk, nsname = tracking.split(":", 2)
    except ValueError:
        raise ValueError("annotation tracking-id illisible")
    if gk != "/ConfigMap" or nsname != "%s/%s" % (meta["namespace"], meta["name"]):
        raise ValueError("tracking-id ne correspond pas à cette ConfigMap")
    app_ns, _, app_name = app_ref.rpartition("_")
    if app_ns and app_ns != argocd_namespace:
        raise ValueError("Application hors du namespace %s" % argocd_namespace)
    app = apps_by_name.get(app_name)
    if app is None:
        raise ValueError("Application %s introuvable" % app_name)
    if not _app_cluster_matches(app, cluster):
        raise ValueError("Application %s ne déploie pas sur ce cluster" % app_name)
    project = _project_of(app)
    if not project:
        raise ValueError("Application %s non rattachée à un projet Console" % app_name)
    return project, app_name


def _is_reserved(group, reserved):
    return any(fnmatch.fnmatchcase(group, pattern) for pattern in reserved)


def select_health_checks(collected, applications, reserved_groups, argocd_cm_data,
                         argocd_namespace, status_annotation, max_lua_size=16384):
    apps_by_name = {a["metadata"]["name"]: a for a in applications}
    reserved = list(reserved_groups)
    # Groups already handled by a socle split key stay owned by the socle.
    for key in (argocd_cm_data or {}):
        prefix = "resource.customizations.health."
        if key.startswith(prefix):
            reserved.append(key[len(prefix):].rsplit("_", 1)[0])

    candidates, decisions = [], []
    for item in collected:
        cluster, cm = item["cluster"], item["configmap"]
        meta = cm["metadata"]
        decision = {
            "cluster": cluster["name"],
            "namespace": meta["namespace"],
            "name": meta["name"],
            "uid": meta.get("uid"),
            "current": (meta.get("annotations") or {}).get(status_annotation),
        }
        decisions.append(decision)
        data = cm.get("data") or {}
        group, kind, lua = data.get("group", "").strip(), data.get("kind", "").strip(), data.get("health.lua", "")
        try:
            if not GROUP_RE.match(group):
                raise ValueError("clé group absente ou invalide (ex. keycloak.hostzero.com)")
            if not KIND_RE.match(kind):
                raise ValueError("clé kind absente ou invalide (ex. KeycloakRealm ou *)")
            if not lua.strip():
                raise ValueError("clé health.lua absente ou vide")
            if len(lua.encode()) > max_lua_size:
                raise ValueError("health.lua dépasse %d octets" % max_lua_size)
            if _is_reserved(group, reserved):
                raise ValueError("groupe %s réservé à la plateforme" % group)
            project, app_name = _owner(cm, cluster, apps_by_name, argocd_namespace)
        except ValueError as err:
            decision["status"] = "rejected: %s" % err
            continue
        decision.update(project=project, app=app_name)
        candidates.append({
            "group": group, "kind": kind, "lua": lua, "project": project,
            "created": meta.get("creationTimestamp", ""), "decision": decision,
        })

    # One project owns an API group: the oldest ConfigMap wins, then by name for stability.
    candidates.sort(key=lambda c: (c["created"], c["decision"]["cluster"],
                                   c["decision"]["namespace"], c["decision"]["name"]))
    owners, chosen = {}, {}
    for c in candidates:
        owner = owners.setdefault(c["group"], c["project"])
        key = "%s/%s" % (c["group"], c["kind"])
        if owner != c["project"]:
            c["decision"]["status"] = "rejected: groupe %s déjà géré par le projet %s" % (c["group"], owner)
        elif key in chosen:
            first = chosen[key]["decision"]
            c["decision"]["status"] = "rejected: %s déjà défini par %s/%s" % (key, first["namespace"], first["name"])
        else:
            chosen[key] = c
            c["decision"]["status"] = "applied: %s" % key

    # A cluster can be declared twice in Argo CD (in-cluster and an external URL):
    # the same ConfigMap (same uid) then gets one decision per view. Keep one,
    # the applied one when there is one, so the annotation does not flip.
    unique = {}
    for d in decisions:
        key = d["uid"] or (d["cluster"], d["namespace"], d["name"])
        kept = unique.get(key)
        if kept is None or (d["status"].startswith("applied") and not kept["status"].startswith("applied")):
            unique[key] = d
    decisions = list(unique.values())

    customizations = {
        key: {"health.lua": chosen[key]["lua"]} for key in sorted(chosen)
    }
    content = yaml.dump(customizations, Dumper=_BlockDumper, default_flow_style=False, sort_keys=True) if customizations else ""
    return {"customizations": content, "decisions": decisions}


def cache_entry(cm):
    """Keep only what the selection needs, to cache a remote cluster's ConfigMap."""
    meta = cm.get("metadata") or {}
    return {
        "metadata": dict(
            {key: meta[key] for key in ("name", "namespace", "uid", "creationTimestamp") if key in meta},
            # Only the tracking annotation matters; the status one would churn the cache.
            annotations={k: v for k, v in (meta.get("annotations") or {}).items()
                         if k == "argocd.argoproj.io/tracking-id"},
        ),
        "data": cm.get("data") or {},
    }


class FilterModule(object):
    def filters(self):
        return {
            "cpn_select_health_checks": select_health_checks,
            "cpn_health_check_cache_entry": cache_entry,
        }

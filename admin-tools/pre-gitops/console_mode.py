"""Reconcile Console's per-zone generation mode with observed Argo Applications."""

from analyse import unique
from snapshot import repository_key

MODES = {"unknown": "Mode Console à confirmer", "deployments": "Déploiements Console",
         "repositories": "GitOps par dépôt d’infrastructure", "none": "Aucun dépôt infra ni déploiement"}
STATES = {"unknown": "Rattachement à confirmer", "deployment": "Fiche trouvée pour ce dépôt et cet environnement",
          "unmapped": "Aucune fiche correspondante", "inactive": "Dépôt hors génération automatique",
          "repository": "Paramètres du dépôt concordants", "review": "Paramètres du dépôt à vérifier"}


def console_status(project, app):
    """A same-repository record prevents blind creation, even when the path differs."""
    deployments = project.get("deployments")
    if not isinstance(deployments, list) or not app["labels"].get("environment.id") or not app["labels"].get("repository.id"):
        return "unknown"
    incomplete = False
    for deployment in deployments:
        if not deployment.get("environmentId"):
            incomplete = True
        elif deployment["environmentId"] == app["labels"]["environment.id"]:
            if not deployment.get("deploymentSources"):
                incomplete = True
            for source in deployment.get("deploymentSources") or []:
                if not source.get("repositoryId"):
                    incomplete = True
                elif source["repositoryId"] == app["labels"]["repository.id"]:
                    return "existing"
    return "unknown" if incomplete else "absent"


def repo_key(project, repo):
    url = repo.get("repoURL")
    if not url and project.get("gitlabGroup") and repo.get("internalRepoName"):
        url = project["gitlabGroup"].rstrip("/") + "/" + repo["internalRepoName"] + ".git"
    return repo.get("repositoryKey") or repository_key(url)


def generation_mode(project):
    if not isinstance(project.get("deployments"), list):
        return "unknown"
    if project["deployments"]:
        return "deployments"
    repos = project.get("repositories")
    if not isinstance(repos, list) or any(type(r.get("isInfra")) is not bool for r in repos):
        return "unknown"
    return "repositories" if any(r["isInfra"] for r in repos) else "none"


def reconcile(project, app, mode):
    labels = app["labels"]
    env = unique(project.get("environments", []), "id", labels.get("environment.id"))
    repo = unique(project.get("repositories", []), "id", labels.get("repository.id"))
    if (not env or not repo or env["name"] != labels.get("environment") or env["cluster"] != app["cluster"]
            or repo["internalRepoName"] != labels.get("repository")):
        return "unknown", "unknown"
    status = console_status(project, app)
    if mode == "deployments":
        return status, {"existing": "deployment", "absent": "unmapped", "unknown": "unknown"}[status]
    if mode == "unknown":
        return status, "unknown"
    if not repo["isInfra"]:
        return status, "inactive"
    if (len(app["sources"]) != 1 or app["conflictingSources"] or not repo_key(project, repo)
            or any(not isinstance(repo.get(k), str) for k in ("deployRevision", "deployPath", "helmValuesFiles"))):
        return status, "review"
    source = app["sources"][0]
    files = repo["helmValuesFiles"].replace("<env>", env["name"]).split(",")
    expected = dict(repositoryKey=repo_key(project, repo), targetRevision=repo["deployRevision"] or "HEAD",
                    path=repo["deployPath"] or ".", valueFiles=[f.strip() for f in files if f.strip()])
    if (any(source[k] != v for k, v in expected.items()) or
            any(source[k] for k in ("inline", "unsupported", "releaseName", "ref", "chart"))):
        return status, "review"
    return status, "repository"

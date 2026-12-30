"""Simulations Helm sur des dépôts Git locaux, sans récupération de dépendances."""

import json
import os
import re
import subprocess
from pathlib import Path

import yaml


class RenderError(Exception):
    """Message public, sans contenu des valeurs ni sortie des sous-processus."""


def command(args, stdin=""):
    try:
        return subprocess.run(
            args, input=stdin, text=True, capture_output=True, check=True, timeout=60,
            env={**os.environ, "KUBECONFIG": os.devnull, "HELM_NO_PLUGINS": "1",
                 "GIT_OPTIONAL_LOCKS": "0", "GIT_ALLOW_PROTOCOL": ""},
        ).stdout
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise RenderError(f"Échec de {args[0]} en local. Vérifier le binaire et les fichiers.") from None


def checkout(directory, source, resolved):
    root = Path(directory).resolve(strict=True)
    git = ["git", "-C", str(root)]
    head = command(git + ["rev-parse", "HEAD"]).strip()
    requested = source.get("targetRevision", "")
    pinned = re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", requested)
    if not (resolved or pinned) or head != (resolved or requested) or (pinned and head != requested):
        raise RenderError("Révision absente ou différente du commit local.")
    return root, head


def local_path(root, relative):
    path = root / relative
    if not relative or Path(relative).is_absolute() or ":" in relative or ".." in Path(relative).parts:
        raise RenderError("Chemin de chart ou de valeurs non local.")
    if not path.exists():
        raise RenderError("Chart ou fichier de valeurs introuvable.")
    if path.resolve(strict=True) != path:
        raise RenderError("Lien symbolique dans le chemin du chart ou des valeurs.")
    if command(["git", "-C", str(root), "--literal-pathspecs", "status", "--porcelain",
                "--ignored", "--untracked-files=all", "--", relative]):
        raise RenderError("Le chart ou les valeurs contiennent des modifications locales.")
    return path


def simulate(app, entries, directory, release, override, kube_version, external):
    spec = app["spec"]
    items = spec.get("sources") or [spec.get("source")]
    producers = [i for i, s in enumerate(items) if s and s.get("path")]
    if (len(producers) != 1 or len(items) > 2 or any(s.get("chart") for s in items)
            or (spec.get("sources") and spec.get("source"))):
        raise RenderError("Le rendu exige un chart Git et au plus un dépôt de valeurs.")
    index = producers[0]
    source = items[index]
    helm = source.get("helm", {})
    if (source.get("ref") or any(k in source for k in ("plugin", "directory", "kustomize"))
            or set(helm) - {"valueFiles", "values", "valuesObject", "releaseName"}):
        raise RenderError("Options de source non reproduites. Fournir les rendus avec --renders.")
    if any(not entry.get("repositoryId") for entry in entries):
        raise RenderError("Dépôt absent ou ambigu dans la Console.")
    namespace = spec["destination"]["namespace"]
    current = helm.get("releaseName") or app["metadata"]["name"]
    for name in (current, release, namespace, override):
        if name is not None and not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", name):
            raise RenderError("Nom de release, namespace ou fullnameOverride invalide.")

    root, revision = checkout(directory, source, entries[index]["resolvedRevision"])
    chart = local_path(root, source["path"])
    if not (chart / "Chart.yaml").is_file() or any(p.is_symlink() for p in chart.rglob("*")):
        raise RenderError("Chart.yaml absent ou lien symbolique dans le chart.")
    info = dict(revision=revision, kubeVersion=kube_version, currentRelease=current,
                targetRelease=release, namespace=namespace,
                helmVersion=command(["helm", "version", "--short"]).strip())
    ref = None
    if len(items) == 2:
        other = items[1 - index]
        ref = other.get("ref")
        if not ref or not external or set(other) - {"repoURL", "ref", "targetRevision"}:
            raise RenderError("Dépôt de valeurs externe absent ou ambigu.")
        values_root, info["valuesRevision"] = checkout(external, other, entries[1 - index]["resolvedRevision"])
    elif external:
        raise RenderError("Dépôt externe fourni sans référence.")

    flags = ["--namespace", namespace, "--kube-version", kube_version]
    used = False
    for path in helm.get("valueFiles", []):
        if path.startswith("$"):
            prefix, _, path = path.partition("/")
            if not ref or prefix != "$" + ref:
                raise RenderError("Référence de valeurs inconnue.")
            used = True
            file = local_path(values_root, path)
        else:
            file = local_path(chart, path)
        if not file.is_file():
            raise RenderError("Fichier de valeurs absent.")
        flags.extend(["-f", str(file)])
    if ref and not used:
        raise RenderError("Dépôt de valeurs inutilisé.")
    inline = json.dumps(helm["valuesObject"]) if "valuesObject" in helm else helm.get("values", "")
    if inline:
        flags.extend(["-f", "-"])

    def render(name, extra=()):
        raw = command(["helm", "template", name, str(chart), *flags, *extra], inline)
        docs = [doc for doc in yaml.safe_load_all(raw) if doc is not None]
        if not docs:
            raise RenderError("Le chart n'a produit aucune ressource.")
        return docs

    result = dict(current=render(current), target=render(release), helm=info)
    if override:
        info["fullnameOverride"] = override
        result["variant"] = render(release, ["--set-string", "fullnameOverride=" + override])
    return result

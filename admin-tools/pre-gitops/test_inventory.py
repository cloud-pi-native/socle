import io
import json
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from inventory import TRACKING, inventory, main


def application(name, project="demo", **metadata):
    labels = {
        "app.kubernetes.io/managed-by": "dso-console",
        "dso/project": project,
        "dso/project.id": project + "-id",
        "dso/environment": "dev",
        "dso/repository": "web",
    }
    return {"kind": "Application", "metadata": dict(name=name, labels=labels, **metadata),
            "spec": {"source": {"helm": {"values": "CANARY"}}}}


class InventoryTests(unittest.TestCase):
    def test_group_by_id_across_label_versions(self):
        old = application("org-demo-dev-web-1234")
        recent = application("demo-prod-web-2222")
        recent["metadata"]["labels"].update({"dso/project.slug": "demo-slug", "dso/environment": "prod",
                                            "dso/repository.id": "repo-id"})
        unrelated = application("another", "another")
        unrelated["metadata"]["labels"]["dso/project"] = "demo"
        result = inventory([old, unrelated, recent])
        self.assertEqual(len(result["projects"]), 2)
        group = result["projects"][1]
        self.assertEqual(group["slug"], "demo-slug")
        self.assertEqual([app["environment"] for app in group["applications"]], ["dev", "prod"])
        self.assertNotIn("CANARY", json.dumps(result))

    def test_exclude_gitops_and_unrelated(self):
        apps = [application("tracked", annotations={TRACKING: "parent:argoproj.io/Application:ns/app"}),
                application("owned", ownerReferences=[{"name": "parent"}]),
                {"kind": "Application", "metadata": {"name": "other"}}]
        for kind in ("root", "infrastructure", "app"):
            app = application(kind)
            app["metadata"]["labels"]["dso/type"] = kind
            apps.append(app)
        self.assertEqual(inventory(apps), {"projects": [], "review": []})

    def test_incomplete_matches_excluded_from_totals(self):
        apps = [application("missing"), application("manager"), application("deleting", deletionTimestamp="today")]
        del apps[0]["metadata"]["labels"]["dso/project.id"]
        del apps[1]["metadata"]["labels"]["app.kubernetes.io/managed-by"]
        result = inventory(apps)
        self.assertFalse(result["projects"])
        self.assertEqual(len(result["review"]), 3)

    @patch("subprocess.check_output")
    def test_single_read_only_call(self, run):
        run.return_value = json.dumps({"items": [application("old")]})
        with patch("sys.argv", ["inventory.py", "--context", "hp", "--json"]), redirect_stdout(io.StringIO()) as out:
            main()
        run.assert_called_once_with(["kubectl", "get", "applications.argoproj.io",
                                     "--namespace=dso-argocd", "-o=json", "--context=hp"])
        self.assertEqual(json.loads(out.getvalue())["projects"][0]["project"], "demo")

    @patch("subprocess.check_output", side_effect=subprocess.CalledProcessError(1, ["kubectl"]))
    def test_failed_connection_is_not_empty_inventory(self, run):
        with patch("sys.argv", ["inventory.py"]), redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                main()
            self.assertEqual(error.exception.code, 1)
            self.assertEqual(out.getvalue(), "")


class NamespaceTests(unittest.TestCase):
    def setUp(self):
        self.direct = application("demo-dev-web")
        self.infra = application("demo-dev-env")
        for app in (self.direct, self.infra):
            app["metadata"]["labels"]["dso/project.id"] = "00000000-0000-0000-0000-000000000024"
            app["spec"]["destination"] = {"name": "cluster", "namespace": "z--10"}
        self.infra["metadata"]["labels"].update({
            "dso/type": "infrastructure",
            "dso/environment.id": "00000000-0000-0000-0000-000000000023",
        })

    def check(self, *others):
        result = inventory([self.direct, *others])
        return result["projects"][0]["applications"][0]["namespaceCheck"]

    def test_uuid_from_infrastructure_and_synced_namespace(self):
        self.assertEqual(self.check(self.infra)["infrastructure"], "sameDestination")
        self.infra["status"] = {"resources": [{"kind": "Namespace", "name": "z--10", "status": "Synced"}]}
        self.assertEqual(self.check(self.infra), dict(
            naming="conformant", expected="z--10", infrastructure="synced", infrastructureNamespace="z--10"))

    def test_historical_name_and_separate_gitops_destination(self):
        self.direct["spec"]["destination"]["namespace"] = "old-org-demo-dev-6293"
        self.assertEqual(self.check()["naming"], "legacy")
        self.assertEqual(self.check(self.infra), dict(
            naming="legacy", expected="z--10", infrastructure="differentNamespace", infrastructureNamespace="z--10"))

    def test_wrong_namespace_not_misclassified_as_legacy(self):
        for name in ("z--11", "org-demo-dev-abcd", "custom"):
            with self.subTest(name=name):
                self.direct["spec"]["destination"]["namespace"] = name
                self.assertEqual(self.check(self.infra)["naming"], "mismatch")
                self.assertEqual(self.check()["naming"], "unknown")

    def test_missing_and_invalid_ids(self):
        self.assertEqual(self.check()["infrastructure"], "missing")
        self.assertEqual(self.check()["naming"], "unknown")
        self.direct["metadata"]["labels"]["dso/environment.id"] = "invalid"
        self.assertEqual(self.check()["naming"], "unknown")
        self.assertEqual(self.check(self.infra)["infrastructure"], "idMismatch")

    def test_do_not_borrow_ambiguous_or_cross_cluster_ids(self):
        self.assertEqual(self.check(self.infra, self.infra)["infrastructure"], "ambiguous")
        self.assertIsNone(self.check(self.infra, self.infra)["expected"])
        self.infra["spec"]["destination"]["name"] = "elsewhere"
        self.assertEqual(self.check(self.infra)["infrastructure"], "differentCluster")
        self.assertIsNone(self.check(self.infra)["expected"])

    def test_direct_ids_without_infra(self):
        self.direct["metadata"]["labels"]["dso/environment.id"] = "00000000-0000-0000-0000-000000000023"
        self.assertEqual(self.check()["naming"], "conformant")
        self.assertEqual(self.check()["infrastructure"], "missing")


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.direct = application("legacy")
        self.direct["spec"]["project"] = "old"
        self.root = application("root")
        self.root["metadata"]["labels"] = {"dso/type": "root"}
        self.root["metadata"]["ownerReferences"] = [{"kind": "ApplicationSet", "name": "zone"}]
        self.root["spec"] = {"project": "shared", "destination": {"server": "https://kubernetes.default.svc",
                                                                 "namespace": "argo"}}
        self.root["status"] = {"resources": [
            {"kind": "Application", "name": "env"}, {"kind": "AppProject", "name": "env"},
            {"kind": "AppProject", "name": "app"}]}
        self.env = application("env")
        self.env["metadata"]["labels"]["dso/type"] = "infrastructure"
        self.env["metadata"]["annotations"] = {TRACKING: "root:argoproj.io/Application:argo/env"}
        self.env["spec"]["project"] = "env"
        self.items = [self.direct, self.root, self.env]
        for app in self.items:
            app["metadata"]["namespace"] = "argo"

    def edges(self):
        group = inventory(self.items, dependencies=True)["projects"][0]
        return {(e["source"], e["relation"], e["target"]): e for e in group["dependencies"]}

    def test_mixed_project(self):
        self.items.append({"kind": "AppProject", "metadata": {
            "name": "app", "namespace": "argo", "annotations": {TRACKING: "root:argoproj.io/AppProject:argo/app"}}})
        edges = self.edges()
        self.assertIn(("ApplicationSet/zone", "owns", "Application/root"), edges)
        self.assertIn(("Application/legacy", "uses", "AppProject/old"), edges)
        self.assertNotIn(("Application/root", "manages", "Application/legacy"), edges)
        for node in ("Application/env", "AppProject/app"):
            edge = edges["Application/root", "manages", node]
            self.assertEqual(edge["evidence"], ["status.resources", "tracking-id"])
            self.assertTrue(edge["targetListed"])
        self.assertFalse(edges["Application/root", "manages", "AppProject/env"]["targetListed"])

    def test_parent_status_only(self):
        self.root["status"]["resources"].append({"kind": "Application", "name": "legacy"})
        result = inventory(self.items)
        self.assertEqual(result["projects"], [])
        self.assertIn("Application/root", result["review"][0]["reasons"][0])
        self.root["spec"]["destination"] = {"name": "remote", "namespace": "argo"}
        self.assertEqual(len(inventory(self.items)["projects"]), 1)

    def test_shared_project_does_not_imply_ownership(self):
        peer = application("peer", "elsewhere")
        peer["metadata"].update(namespace="argo", ownerReferences=[{"kind": "ApplicationSet", "name": "other"}])
        peer["spec"]["project"] = "old"
        self.items.append(peer)
        edges = self.edges()
        self.assertIn(("Application/peer", "uses", "AppProject/old"), edges)
        self.assertNotIn(("Application/peer", "manages", "Application/legacy"), edges)

    def test_zone_parent_does_not_expand_other_projects(self):
        self.items.append({"kind": "AppProject", "metadata": {
            "name": "shared", "namespace": "argo", "annotations": {TRACKING: "zone:argoproj.io/AppProject:argo/shared"}}})
        self.items.append({"kind": "Application", "metadata": {"name": "zone", "namespace": "argo"},
                           "spec": {"destination": {"name": "in-cluster", "namespace": "argo"}},
                           "status": {"resources": [{"kind": "Application", "name": "unrelated"}]}})
        edges = self.edges()
        self.assertIn(("Application/zone", "manages", "AppProject/shared"), edges)
        self.assertNotIn("unrelated", str(edges))

    def test_organization_era_without_id(self):
        labels = self.direct["metadata"]["labels"]
        del labels["dso/project.id"]
        labels["dso/organization"] = "org"
        result = inventory([self.direct], dependencies=True)
        self.assertEqual(result["projects"][0]["organization"], "org")

    @patch("subprocess.check_output")
    def test_dependency_cli(self, run):
        run.return_value = json.dumps({"items": self.items})
        with patch("sys.argv", ["inventory.py", "--dependencies"]), redirect_stdout(io.StringIO()) as out:
            main()
        run.assert_called_once_with(["kubectl", "get", "applications.argoproj.io,appprojects.argoproj.io",
                                     "--namespace=dso-argocd", "-o=json"])
        self.assertIn("Application/legacy utilise AppProject/old", out.getvalue())
        self.assertNotIn("CANARY", out.getvalue())

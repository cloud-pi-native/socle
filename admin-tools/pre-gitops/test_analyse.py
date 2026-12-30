import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path

from analyse import TRACKING, analyse, markdown, quota_checks

HERE = Path(__file__).parent


def fixture(name):
    return json.loads((HERE / "fixtures" / (name + ".json")).read_text())


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.project = fixture("project")
        self.inventory = fixture("inventory")
        self.app = self.inventory["items"][0]
        self.meta = self.app["metadata"]
        self.sources = self.app["spec"]["sources"]
        self.evidence = fixture("evidence")
        self.renders = self.evidence["applications"][self.meta["name"]]

    def plan(self, **kwargs):
        return analyse("test", self.project, self.inventory, evidence=self.evidence, **kwargs)

    def row(self, **kwargs):
        return self.plan(**kwargs)["applications"][0]

    def test_inventory(self):
        for kind in ("root", "infrastructure", "app"):
            app = deepcopy(self.app)
            app["metadata"]["name"] = kind
            app["metadata"]["labels"]["dso/type"] = kind
            if kind == "root":
                app["metadata"]["labels"] = {"dso/projet": "demo", "dso/type": kind}
            self.inventory["items"].append(app)
        rows = self.plan()["applications"]
        self.assertEqual([r["category"] for r in rows], ["gérée", "directe", "infrastructure", "infrastructure"])
        self.assertEqual(sum("comparison" in r for r in rows), 1)

    def test_ownership(self):
        self.meta["annotations"] = {TRACKING: "parent:argoproj.io/Application:argocd/demo-dev-todo"}
        self.assertEqual(self.row()["category"], "gérée")
        del self.meta["annotations"]
        self.meta["ownerReferences"] = [{"name": "parent"}]
        self.assertEqual(self.row()["category"], "gérée")
        self.meta["labels"]["dso/project.id"] = "other"
        self.assertEqual(self.row()["category"], "ambiguë")

    def test_mapping(self):
        for label in ("dso/environment.id", "dso/repository.id", "dso/project.id"):
            with self.subTest(label=label):
                value = self.meta["labels"].pop(label)
                self.assertEqual(self.row()["category"], "ambiguë")
                self.meta["labels"][label] = value
        self.app["spec"]["destination"]["name"] = "elsewhere"
        self.assertEqual(self.row()["category"], "ambiguë")

    def test_external(self):
        rows = self.row()["sources"]
        self.assertEqual([r["repositoryId"] for r in rows], ["r1", "r2"])
        self.assertEqual([r["resolvedRevision"] for r in rows], ["abc1234", "def5678"])
        self.assertEqual(rows[0]["valueFiles"], [
            {"ref": None, "path": "base.yaml"}, {"ref": "config", "path": "dev.yaml"},
            {"ref": None, "path": "last.yaml"}])
        self.assertFalse(rows[1]["producer"])

    def test_ambiguous_sources(self):
        self.sources[1]["ref"] = "other"
        self.assertIn("non résolue", str(self.row()["issues"]))
        self.assertIn("sans référence", str(self.row()["issues"]))
        self.sources[1]["path"] = "manifests"
        self.assertEqual(self.row()["category"], "ambiguë")
        self.assertEqual(len(self.plan()["applications"]), 1)
        self.sources.append(deepcopy(self.sources[1]))
        self.assertIn("répétées", str(self.row()["issues"]))
        self.sources[1]["repoURL"] = "unknown"
        self.assertIn("Dépôt absent", str(self.row()["issues"]))

    def test_six_tracked_resources(self):
        self.app["spec"]["source"] = self.app["spec"].pop("sources")[0]
        self.app["spec"]["source"]["helm"].pop("valueFiles")
        self.app["status"]["sync"] = "Synced"
        current = []
        resources = []
        for i, (kind, group) in enumerate([("Deployment", "apps")] * 2 + [("Service", "")] * 2 +
                                           [("Ingress", "networking.k8s.io"), ("Cluster", "postgresql.cnpg.io")]):
            name = f"old-{i}"
            current.append({"kind": kind, "apiVersion": f"{group}/v1" if group else "v1",
                            "metadata": {"name": name}, "spec": {}})
            resources.append({"tracking": f"demo-dev-todo:{group}/{kind}:demo-dev/{name}"})
        target = deepcopy(current)
        for doc in target:
            doc["metadata"]["name"] += "-new"
        self.renders.update(current=current, target=target)
        row = self.row(resources=resources)
        self.assertEqual(len(row["comparison"]["removed"]), 6)
        self.assertEqual(len(row["comparison"]["routes"]), 2)
        self.assertEqual(len(row["comparison"]["storage"]), 2)
        self.assertNotIn("ne confirme pas", str(row["issues"]))
        self.assertIn("non attestée", str(row["issues"]))
        self.renders["target"] = deepcopy(current)
        for doc in self.renders["target"][:4]:
            doc["spec"]["selector"] = {"app": "new"}
        diff = self.row()["comparison"]
        self.assertEqual(diff["removed"], [])
        self.assertEqual(len(diff["changedSelectors"]), 4)

    def test_policy_and_hooks(self):
        self.renders["current"].append({"kind": "Job", "apiVersion": "batch/v1",
                                        "metadata": {"name": "test", "annotations": {"helm.sh/hook": "test"}}})
        row = self.row()
        self.assertEqual(row["comparison"]["currentHooks"], ["batch/Job:demo-dev/test"])
        self.assertEqual(row["comparison"]["removed"], ["postgresql.cnpg.io/Cluster:demo-dev/todo-db"])
        self.assertIn("helm.valuesObject", row["target"]["changes"])
        self.assertIn("syncPolicy", row["target"]["changes"])
        self.assertIn("cascade", str(row["issues"]))

    def test_missing_evidence(self):
        self.evidence.clear()
        self.project["environments"].append({"id": "e2", "name": "prod", "cluster": "test"})
        self.project["deployments"].append({"id": "d1"})
        plan = self.plan()
        self.assertIsNone(plan["selectedStrategy"])
        self.assertIs(plan["canApply"], False)
        report = markdown(plan)
        for phrase in ("Quotas", "Rendus", "Application cible absente", "absent de l'inventaire", "déjà présents"):
            self.assertIn(phrase, report)

    def test_no_payloads(self):
        self.sources[0]["repoURL"] = "https://user:CANARY@example.invalid/git"
        self.sources[0]["helm"].update(values="CANARY", parameters=[{"value": "CANARY"}])
        self.renders["current"].append({"apiVersion": "v1", "kind": "Secret",
                                        "metadata": {"name": "example"}, "data": {"key": "CANARY"}})
        plan = self.plan()
        self.assertNotIn("CANARY", json.dumps(plan) + markdown(plan))

    def test_quotas(self):
        quota = self.evidence["quotas"]["e1"][0]
        self.assertIn("insuffisante", str(quota_checks([quota])))
        quota["extra"]["requests.cpu"] = "500m"
        self.assertEqual(quota_checks([quota]), [])
        quota["hard"]["requests.cpu"] = "1500m"
        self.assertIn("atteint", str(quota_checks([quota])))

    def test_cli(self):
        cmd = [sys.executable, "analyse.py", "--platform", "test", "--project", "fixtures/project.json",
               "--inventory", "fixtures/inventory.json", "--evidence", "fixtures/evidence.json"]
        for fmt, expected in (("md", markdown(self.plan())), ("json", json.dumps(self.plan(), ensure_ascii=False, indent=2))):
            self.assertEqual(subprocess.check_output(cmd + ["--format", fmt], cwd=HERE, text=True), expected + "\n")
        result = subprocess.run(cmd + ["--apply"], cwd=HERE, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)

    def test_yaml_inputs(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "render.yaml"
            path.write_text("---\napiVersion: v1\nkind: Secret\nmetadata: {name: demo}\ndata: {key: CANARY}\n---\n")
            cmd = [sys.executable, "analyse.py", "--platform", "test", "--project", "fixtures/project.json",
                   "--inventory", "fixtures/inventory.json", "--renders", "demo-dev-todo", str(path), str(path)]
            result = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout)["applications"][0]["comparison"]["changed"], [])
            self.assertNotIn("CANARY", result.stdout)
            path.write_text("data: [CANARY")
            result = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("CANARY", result.stderr + result.stdout)

    def test_baseline_and_storage(self):
        old = dict(name=self.meta["name"], project="demo-dev", sameSpec=True, tracking=None,
                   sync="Synced", health="Healthy", operation="Succeeded")
        claim = dict(kind="PersistentVolumeClaim", name="db", volume="pv1", uid="uid1")
        other = dict(claim, namespace="other")
        row = self.row(baseline=[old], resources=[claim, other])
        self.assertNotIn("État initial", str(row["issues"]))
        self.assertEqual(row["candidatePVCs"], [dict(name="db", volume="pv1", uid="uid1", namespace=None)])
        old["tracking"] = "parent"
        self.assertEqual(self.row(baseline=[old])["category"], "ambiguë")

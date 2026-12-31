import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from counterparts import console_status
from inventory import Dependencies, inventory, replay, report_projects
from snapshot import snapshot
from test_inventory_report import example


class CounterpartTests(unittest.TestCase):
    def setUp(self):
        self.items = example()
        self.root, self.infra, self.old, _ = self.items
        self.old["metadata"]["labels"]["dso/repository.id"] = "repo"
        self.old["spec"]["source"] = dict(path="helm/", repoURL="https://git.example.invalid/app",
                                         targetRevision="main")
        self.old["status"] = dict(sync=dict(status="Synced", revision="a"*40),
                                  resources=[dict(kind="Service", name="web")])
        self.peer = deepcopy(self.old)
        self.peer["metadata"]["labels"]["dso/type"] = "app"
        self.peer["metadata"]["name"] = "new"
        self.peer["spec"]["project"] = "demo-app"
        self.root["status"]["resources"].append(dict(kind="Application", name="new"))
        self.items.append(self.peer)

    def export(self):
        graph = Dependencies(self.items)
        candidates = inventory(self.items, graph=graph)
        groups, other = report_projects(self.items, graph, candidates)
        return snapshot(self.items, graph, groups, other, [], "example", "argo", None, "test", "example")

    def decision(self):
        return self.export()["counterparts"]["legacy"]

    def test_strong_with_different_policy(self):
        self.peer["metadata"]["finalizers"] = ["cleanup"]
        self.peer["status"]["sync"]["status"] = "OutOfSync"
        result = self.decision()
        self.assertEqual(result["category"], "strong")
        self.assertEqual(result["matches"][0]["policyDifferences"], ["finalizers"])
        self.assertEqual(result["matches"][0]["sync"], "OutOfSync")
        self.assertEqual(len(result["overlaps"]["new"]), 1)

    def test_same_count_different_identity_and_hidden_values(self):
        self.peer["status"]["resources"][0]["name"] = "backend"
        self.assertEqual(self.decision()["category"], "divergent")
        self.peer["status"]["resources"][0]["name"] = "web"
        for app in (self.peer, self.old):
            app["spec"]["source"]["helm"] = {"values": "CANARY"}
        self.assertEqual(self.decision()["category"], "divergent")
        self.assertNotIn("CANARY", json.dumps(self.export()))

    def test_resource_namespace_and_cluster(self):
        self.peer["spec"]["destination"]["namespace"] = "other"
        self.assertEqual(self.decision()["category"], "other-destination")
        self.assertFalse(self.decision()["overlaps"])
        self.peer["status"]["resources"][0]["namespace"] = "z--10"
        self.assertIn("new", self.decision()["overlaps"])
        self.peer["spec"]["destination"]["name"] = "remote"
        self.assertFalse(self.decision()["overlaps"])

    def test_multiple_candidates(self):
        extra = deepcopy(self.peer)
        extra["metadata"]["name"] = "another"
        self.items.append(extra)
        self.assertEqual(self.decision()["category"], "ambiguous")

    def test_cross_environment_collision(self):
        self.peer["metadata"]["labels"]["dso/environment"] = "testing"
        self.assertEqual(self.decision()["category"], "ambiguous")
        self.assertIn("new", self.decision()["overlaps"])

    def test_no_peer_empty_and_missing_root(self):
        self.items = [self.old]
        result = self.decision()
        self.assertEqual(result["category"], "candidate")
        self.assertEqual(result["environmentKind"], "Fully legacy")
        self.old["status"]["resources"] = []
        self.assertEqual(self.decision()["category"], "empty")

    def test_console_needs_explicit_records(self):
        app = self.export()["applications"]["legacy"]
        self.assertEqual(console_status({}, app), "unknown")
        self.assertEqual(console_status({"deployments": []}, app), "absent")
        self.assertEqual(console_status({"deployments": [{"id": "test"}]}, app), "unknown")
        record = {"environmentId": app["labels"]["environment.id"], "deploymentSources": [{"repositoryId": "repo"}]}
        self.assertEqual(console_status({"deployments": [record]}, app), "existing")

    def test_recover_pre_type_root_in_v1_and_offline_cli(self):
        self.root["metadata"]["labels"] = {}
        self.root["metadata"]["ownerReferences"][0]["name"] = "dso-appset"
        self.root["spec"].update(project="dso-project", source=dict(path="charts/dso-env"))
        del self.peer["metadata"]["labels"]["dso/type"]
        self.items.remove(self.old)
        self.items.remove(self.infra)
        data = self.export()
        self.assertEqual(len(data["projects"]), 1)
        data.update(projects=[], other=["new", "demo-root"])
        del data["counterparts"]
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "old.json"
            dest = Path(tmp) / "new.json"
            src.write_text(json.dumps(data))
            tool = Path(__file__).with_name("inventory.py")
            subprocess.run([sys.executable, "-BS", tool, "--from-export", src, "--export", dest],
                           check=True, capture_output=True)
            self.assertEqual(json.loads(src.read_text()), data)
            output = json.loads(dest.read_text())
            self.assertEqual(output["projects"][0]["environments"][0]["managed"], ["new"])
            self.assertEqual(output["capturedAt"], data["capturedAt"])
        data["dependencies"] = [e for e in data["dependencies"] if e["relation"] != "owns"]
        replay(data)
        self.assertEqual(data["projects"], [])

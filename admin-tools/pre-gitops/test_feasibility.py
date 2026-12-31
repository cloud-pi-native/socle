import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from feasibility import GATES, assess
from inventory import Dependencies, inventory, report_projects
from snapshot import snapshot
from test_inventory_report import example


HERE = Path(__file__).parent
PID = "00000000-0000-4000-8000-000000000001"
EID = "00000000-0000-4000-8000-000000000002"
RID = "00000000-0000-4000-8000-000000000003"


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.items = example()
        root, infra, legacy, project = self.items
        self.legacy = legacy
        for app in (root, infra, legacy):
            state = app.setdefault("status", {})
            state.update(sync=dict(status="Synced", revision="a"*40), health=dict(status="Healthy"))
            if app != root:
                app["metadata"]["labels"].update({"dso/project.id": PID, "dso/environment.id": EID,
                                                  "dso/repository.id": RID})
        for app, chart in ((root, "dso-env"), (infra, "dso-ns")):
            app["spec"]["source"] = dict(path="charts/" + chart, targetRevision=chart + "-1.0")
        from inventory import compress_uuid
        ns = compress_uuid(EID) + "--" + compress_uuid(PID)
        for app in (infra, legacy):
            app["spec"]["destination"]["namespace"] = ns
        infra["status"]["resources"][0]["name"] = ns
        self.items.append(dict(kind="AppProject", metadata=dict(namespace="argo", name="old")))
        self.source = dict(path="chart", repoURL="https://git.invalid/web.git", targetRevision="main")
        legacy["spec"]["source"] = self.source
        legacy["status"]["resources"] = [dict(kind="Service", name="web", namespace=ns)]
        target = deepcopy(legacy)
        target["metadata"]["name"] = "demo-app-web"
        target["spec"]["project"] = "demo-app"
        self.console = [dict(id=PID, slug="demo", zone="default", argoNamespace="argo", deployments=[],
                             gitlabGroup="https://git.invalid", repositories=[dict(id=RID, internalRepoName="web")],
                             environments=[dict(id=EID, name="dev", cluster="workloads", autosync=False)])]
        doc = dict(kind="Service", apiVersion="v1", metadata=dict(name="web"))
        self.evidence = dict(claims={EID: []}, projects={PID: dict.fromkeys(GATES, True)},
                             quotas={EID: [dict(hard={"cpu": "1"}, used={"cpu": "200m"}, extra={"cpu": "100m"})]},
                             applications={"legacy": dict(current=[doc], target=[doc], targetApplication=target)})

    def export(self):
        graph = Dependencies(self.items)
        candidates = inventory(self.items, graph=graph)
        projects, other = report_projects(self.items, graph, candidates)
        for group in projects:
            for env in group["environments"].values():
                for d in env["destinations"]:
                    d["phase"] = "Active"
        return snapshot(self.items, graph, projects, other, [], "example", "argo", None, "default", "example")

    def plan(self):
        data = self.export()
        return assess(data, data["projects"][0], self.console, self.evidence, {}, {})

    def test_equivalent_requires_complete_evidence(self):
        plan = self.plan()
        self.assertEqual(plan["classification"], "automatable", plan["findings"])
        self.assertFalse(plan["canApply"])
        self.assertIsNone(plan["selectedStrategy"])
        self.assertEqual(plan["proposals"][0]["deploymentSources"][0]["repositoryId"], RID)
        for key in ("quotas", "projects", "applications"):
            with self.subTest(key=key):
                old = self.evidence.pop(key)
                self.assertEqual(self.plan()["classification"], "undetermined")
                self.assertNotIn("proposals", self.plan())
                self.evidence[key] = old

    def test_secret_filter_and_inline(self):
        self.source["helm"] = dict(values="CANARY", valuesObject=dict(password="CANARY"),
                                   parameters=[{"value": "CANARY"}], valueFiles=["https://user:CANARY@example.invalid"])
        self.source["repoURL"] = "https://user:CANARY@example.invalid/web.git"
        self.legacy["metadata"]["annotations"] = {"untrusted": "CANARY"}
        self.assertNotIn("CANARY", json.dumps(self.export()))
        self.assertNotIn("CANARY", json.dumps(self.plan()))
        self.assertIn("inline", [f["code"] for f in self.plan()["findings"]])

    def test_assisted_and_blocked(self):
        self.source["helm"] = {"valuesObject": {"a": 1}}
        self.assertEqual(self.plan()["classification"], "assisted")
        self.source["helm"]["releaseName"] = "old"
        self.assertEqual(self.plan()["classification"], "blocked")
        self.assertNotIn("proposals", self.plan())

    def test_external_order_and_multiple_producers(self):
        external = dict(ref="cfg", repoURL="https://git.invalid/config.git", targetRevision="main")
        self.source["helm"] = dict(valueFiles=["first.yaml", "$cfg/env.yaml", "last.yaml"])
        self.legacy["spec"]["sources"] = [self.legacy["spec"].pop("source"), external]
        self.legacy["status"]["sync"]["revisions"] = ["a"*40, "b"*40]
        self.console[0]["repositories"].append(dict(id="00000000-0000-4000-8000-000000000004", internalRepoName="config"))
        mapping = self.plan()["applications"][0]["mapping"]
        self.assertEqual([v["type"] for v in mapping["valueSources"]], ["internal", "external", "internal"])
        external["path"] = "extra"
        self.assertEqual(self.plan()["classification"], "blocked")

    def test_generation_drift(self):
        original = deepcopy(self.legacy)
        original["metadata"]["generation"] = 42
        data = self.export()
        report = assess(data, data["projects"][0], self.console, {}, {"legacy": {"release": "demo"}}, {"legacy": original})
        self.assertIn("drift", [f["code"] for f in report["findings"]])
        self.assertNotIn("proposals", report)

    def test_bulk_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            inv = path / "inv.json"
            html = path / "report.html"
            run = [sys.executable, "-B"]
            subprocess.run(run + ["inventory.py", "--stdin", "--html", str(html), "--export", str(inv)],
                           cwd=HERE, input=json.dumps({"items": self.items}), text=True, capture_output=True, check=True)
            self.assertTrue(html.exists())
            self.assertNotIn("CANARY", inv.read_text())
            cmd = run + ["analyse-migration.py", "--inventory", str(inv), "--all", "--output", str(path / "bulk")]
            subprocess.run(cmd, cwd=HERE, capture_output=True, check=True)
            root = path / "bulk"
            self.assertTrue((root / "migration-overview.html").exists())
            self.assertEqual(json.loads((root / "migration-overview.json").read_text())["counts"], {"undetermined": 1})
            self.assertEqual(len(list(root.rglob("migration-plan.md"))), 1)
            self.assertFalse(list(root.rglob("proposed-deployments.json")))
            self.assertNotEqual(subprocess.run(cmd, cwd=HERE, capture_output=True).returncode, 0)
            inv.write_text('{"schema":"future"}')
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(path / "invalid")], cwd=HERE, capture_output=True).returncode, 0)

    def test_repository_gitops_without_direct_app(self):
        data = self.export()
        group = data["projects"][0]
        env = group["environments"][0]
        env["managed"], env["direct"] = env["direct"], []
        self.console[0]["repositories"][0].update(isInfra=True, deployPath="chart", deployRevision="main",
                                                  helmValuesFiles="")
        plan = assess(data, group, self.console, {}, {}, {})
        self.assertEqual(plan["classification"], "no-direct-app")
        self.assertEqual(plan["consoleMode"], "repositories")
        self.assertEqual(plan["managedApplications"][0]["configuration"], "repository")
        self.console[0]["zone"] = "other"
        plan = assess(data, group, self.console, {}, {}, {})
        self.assertEqual(plan["consoleMode"], "unknown")

    def test_namespace_and_zone_scope(self):
        data = self.export()
        data["projects"][0]["environments"][0]["destinations"][0]["naming"] = "legacy"
        report = assess(data, data["projects"][0], self.console, self.evidence, {}, {})
        self.assertEqual(report["classification"], "blocked")
        self.console[0]["deployments"].append(dict(id="existing"))
        self.console[0]["environments"].append(dict(name="prod"))
        self.assertEqual({"environments", "deployments"}, {f["code"] for f in self.plan()["findings"]})

    def test_eleven_projects(self):
        items = []
        for i in range(11):
            for obj in deepcopy(self.items):
                meta = obj["metadata"]
                meta["name"] += f"-{i}"
                if obj["kind"] == "Application" and meta["labels"].get("dso/project.id"):
                    meta["labels"].update({"dso/project.id": str(i), "dso/project": f"demo{i}"})
                items.append(obj)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            inv = path / "inventory.json"
            run = [sys.executable, "-B", "-S"]
            subprocess.run(run + ["inventory.py", "--stdin", "--export", str(inv)], cwd=HERE,
                           input=json.dumps({"items": items}), text=True, capture_output=True, check=True)
            for args, count in ((["--all"], 11), (["--project", "demo5"], 1)):
                out = path / str(count)
                subprocess.run(run + ["analyse-migration.py", "--inventory", str(inv), *args, "--output", str(out)],
                               cwd=HERE, capture_output=True, check=True)
                result = json.loads((out / "migration-overview.json").read_text())
                self.assertEqual(len(result["projects"]), count)
                self.assertEqual(result["projectsByFinding"]["console"], count)
                self.assertEqual(len(list(out.rglob("analysis.json"))), count)
                self.assertFalse(list(out.rglob("proposed-deployments.json")))

    def test_zero_quota_no_extra_demand(self):
        quota = self.evidence["quotas"][EID][0]
        for field in ("hard", "used", "extra"):
            quota[field]["gpu"] = "0"
        self.assertEqual(self.plan()["classification"], "automatable")
        quota["extra"]["gpu"] = "1"
        self.assertEqual(self.plan()["classification"], "assisted")
        self.assertNotIn("proposals", self.plan())

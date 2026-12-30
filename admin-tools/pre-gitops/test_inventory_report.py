import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from inventory import main
from test_inventory import application


def example():
    root = application("demo-root")
    root["metadata"].update(labels={"dso/type": "root"},
                            ownerReferences=[{"kind": "ApplicationSet", "name": "zone"}])
    root["spec"] = {"project": "shared", "destination": {"name": "in-cluster", "namespace": "argo"}}
    root["status"] = {"resources": [{"kind": "Application", "name": "demo-env"},
                                    {"kind": "AppProject", "name": "demo-app"}]}
    infra = application("demo-env")
    infra["metadata"]["labels"]["dso/type"] = "infrastructure"
    infra["spec"]["project"] = "demo-env"
    infra["status"] = {"sync": {"status": "OutOfSync"}, "resources": [
        {"kind": "Namespace", "name": "z--10", "status": "Synced"}]}
    direct = application("legacy")
    direct["spec"]["project"] = "old"
    for app in (infra, direct):
        app["metadata"]["labels"].update({"dso/project.id": "00000000-0000-0000-0000-000000000024",
                                          "dso/environment.id": "00000000-0000-0000-0000-000000000023"})
        app["spec"]["destination"] = {"name": "workloads", "namespace": "z--10"}
    items = [root, infra, direct, {"kind": "AppProject", "metadata": {"name": "demo-app"}}]
    for item in items:
        item["metadata"]["namespace"] = "argo"
    return items


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "report.html"

    def run_cli(self, *args):
        with patch("sys.argv", ["inventory.py", "--html", str(self.path), *args]), redirect_stdout(io.StringIO()):
            main()
        return self.path.read_text(encoding="utf-8")

    def offline(self, items):
        with patch("sys.stdin", io.StringIO(json.dumps({"items": items}))), patch("subprocess.check_output") as run:
            page = self.run_cli("--stdin")
            run.assert_not_called()
            return page

    def test_mixed_and_escaped(self):
        items = example()
        items[2]["metadata"]["name"] = "a</script><script>alert(1)</script>"
        page = self.offline(items)
        for text in ("1 deployment projects", "1</b>Mixed", "ApplicationSet/zone", "AppProject/demo-app",
                     "demo-root", "Argo CD Namespace Synced", "Kubernetes Not checked", "OutOfSync",
                     "a&lt;/script&gt;", "Direct workload", "Offline export / argo"):
            self.assertIn(text, page)
        self.assertNotIn("CANARY", page)
        self.assertNotIn("<script>alert", page)
        self.assertEqual(page.count("<script>"), 1)

    def test_all_categories_and_old_chart(self):
        items = example()
        del items[1]["metadata"]["labels"]["dso/type"]
        for role, project in (("app", "second"), ("infrastructure", "third"), (None, "fourth")):
            item = application("app-" + project, project, namespace="argo")
            if role:
                item["metadata"]["labels"]["dso/type"] = role
            items.append(item)
        page = self.offline(items)
        for kind in ("Mixed", "Infrastructure only", "GitOps workloads", "Fully legacy"):
            self.assertIn("1</b>" + kind, page)
        self.assertIn("4 deployment projects", page)
        self.assertIn("0 deployment projects", self.offline([]))

    @patch("subprocess.check_output")
    def test_live_context_and_verification(self, run):
        items = example()
        labels = items[1]["metadata"]["labels"]
        obj = {"metadata": {"name": "z--10", "labels": labels,
                            "annotations": {"argocd.argoproj.io/tracking-id": "demo-env:/Namespace:z--10/z--10"}},
               "status": {"phase": "Active"}}
        run.side_effect = ["control\n", json.dumps({"items": items}), json.dumps(obj)]
        page = self.run_cli("--kubeconfig", "config", "-n", "argo", "--verify-namespaces", "workloads=file")
        self.assertIn("control / argo", page)
        self.assertIn("Active · Synced", page)
        self.assertIn("--context=control", run.call_args_list[1].args[0])
        self.assertIn("applications.argoproj.io,appprojects.argoproj.io", run.call_args_list[1].args[0])
        self.assertEqual(run.call_args.args[0], ["kubectl", "--kubeconfig=file", "get", "namespace",
                                                 "z--10", "--ignore-not-found", "-o=json"])

    @patch("subprocess.check_output")
    def test_unmatched_and_missing_namespace(self, run):
        items = example()
        items[2]["spec"]["destination"] = {"name": "other", "namespace": "legacy-demo-dev-6293"}
        run.side_effect = [json.dumps({"items": items}), '{"items": []}']
        page = self.run_cli("--context", "control", "--verify-namespaces", "workloads=file")
        self.assertIn("Name legacy", page)
        self.assertIn("Kubernetes Not found", page)
        self.assertIn("Kubernetes Not checked", page)
        self.assertEqual(run.call_count, 2)

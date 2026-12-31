import importlib.util
import json
from pathlib import Path
from subprocess import CompletedProcess
import sys
import tempfile
import unittest
from unittest.mock import patch

from console_mode import generation_mode, reconcile
from snapshot import repository_key, source_info

spec = importlib.util.spec_from_file_location("export_console", Path(__file__).with_name("export-console.py"))
export = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export)


class ConsoleTests(unittest.TestCase):
    def setUp(self):
        self.repo = dict(id="r", internalRepoName="chart", isInfra=True, deployPath="", deployRevision="",
                         helmValuesFiles="common.yaml, values-<env>.yaml")
        self.project = dict(id="p", slug="demo", argoNamespace="dso-argocd", zone="test", capturedAt="now",
                            repositories=[self.repo], deployments=[],
                            environments=[dict(id="e", name="dev", cluster="test")])
        self.url = "https://git.invalid/projects/demo/chart.git"
        self.app = dict(labels={"environment.id": "e", "environment": "dev", "repository.id": "r",
                                "repository": "chart"}, cluster="test", conflictingSources=False,
                        sources=[source_info(dict(path=".", repoURL=self.url, targetRevision="HEAD",
                                                  helm=dict(valueFiles=["common.yaml", "values-dev.yaml"])), None)])

    def test_primary_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "console.json"
            args = ["export-console.py", "--zone", "test", "--project", "demo", "--output", str(out),
                    "--gitlab-group-root", "https://git.invalid/projects/"]
            with patch.object(sys, "argv", args), patch.object(export.subprocess, "run") as run:
                run.side_effect = [CompletedProcess([], 0, "primary"), CompletedProcess([], 0, json.dumps(self.project))]
                export.main()
                cmd = run.call_args.args[0]
                self.assertIn("primary", cmd)
                self.assertIn("project=demo", cmd)
                sql = run.call_args.kwargs["input"]
                self.assertIn("READ ONLY;", sql)
                self.assertTrue(sql.rstrip().endswith("ROLLBACK;"))
                self.assertIn("z.slug = :'zone'", sql)
                self.assertNotRegex(sql, "externalRepoUrl|externalUserName|Kubeconfig|ProjectPlugin")
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            self.assertNotIn("git.invalid", out.read_text())
            project = json.loads(out.read_text())["projects"][0]
            self.assertEqual(reconcile(project, self.app, generation_mode(project)), ("absent", "repository"))

    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "console.json"
            for flags, result in [([], CompletedProcess([], 0, "pod-a pod-b")),
                                  (["--local"], CompletedProcess([], 1, "partial", "CANARY")),
                                  (["--local"], CompletedProcess([], 0, ""))]:
                args = ["export-console.py", "--zone", "test", "--output", str(out), *flags]
                with patch.object(sys, "argv", args), patch.object(export.subprocess, "run", return_value=result), \
                        patch("sys.stderr") as err, self.assertRaises(SystemExit):
                    export.main()
                self.assertNotIn("CANARY", str(err.mock_calls))
                self.assertFalse(out.exists())

    def test_modes(self):
        self.assertEqual(generation_mode({}), "unknown")
        self.assertEqual(generation_mode(self.project), "repositories")
        self.assertEqual(reconcile(self.project, self.app, "repositories")[1], "review")
        self.repo["repositoryKey"] = repository_key(self.url)
        self.app["sources"][0]["valueFiles"].reverse()
        self.assertEqual(reconcile(self.project, self.app, "repositories")[1], "review")
        self.repo["isInfra"] = False
        self.assertEqual(generation_mode(self.project), "none")
        self.assertEqual(reconcile(self.project, self.app, "none"), ("absent", "inactive"))
        self.project["deployments"] = [dict(environmentId="other", deploymentSources=[dict(repositoryId="r")])]
        self.assertEqual(generation_mode(self.project), "deployments")
        self.assertEqual(reconcile(self.project, self.app, "deployments"), ("absent", "unmapped"))
        self.project["deployments"][0]["environmentId"] = "e"
        self.assertEqual(reconcile(self.project, self.app, "deployments"), ("existing", "deployment"))

    def test_redaction(self):
        self.repo["helmValuesFiles"] = "https://user:CANARY@example.invalid"
        export.filter_paths(self.repo)
        self.assertNotIn("CANARY", str(self.repo))

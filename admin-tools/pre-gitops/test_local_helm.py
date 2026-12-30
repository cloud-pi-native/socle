import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import local_helm
from analyse import analyse, markdown
from test_analyse import fixture


class LocalHelmTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.inventory = fixture("inventory")
        self.app = self.inventory["items"][0]
        self.name = self.app["metadata"]["name"]
        self.options = dict(directory=self.root, release="future", override=self.name,
                            kube_version="1.33.0", external=self.root / "config")

    def plan(self):
        return analyse("test", fixture("project"), self.inventory, helm_options={self.name: self.options})

    @unittest.skipUnless(shutil.which("helm"), "Helm absent")
    def test_real_helm_with_ordered_values(self):
        chart = self.root / "chart"
        (chart / "templates").mkdir(parents=True)
        (self.root / "config").mkdir()
        (chart / "Chart.yaml").write_text("apiVersion: v2\nname: example\nversion: 0.1.0\n")
        (chart / "base.yaml").write_text("layer: first\n")
        (self.root / "config/dev.yaml").write_text("layer: second\nexternal: true\n")
        (chart / "last.yaml").write_text("layer: last\nreplicaCount: 9\n")
        (chart / "templates/resources.yaml").write_text("""
{{- if or (ne .Values.layer "last") (not .Values.external) (ne (int .Values.replicaCount) 1) }}
{{ fail "incorrect values" }}
{{- end }}
{{- $name := default .Release.Name .Values.fullnameOverride }}
{{- range $index, $kind := list "Deployment" "Deployment" "Service" "Service" "Ingress" "Cluster" }}
---
apiVersion: v1
kind: {{ $kind }}
metadata:
  name: {{ $name }}-{{ $index }}
{{- if lt $index 4 }}
spec:
  selector:
    app: {{ $.Release.Name }}
{{- end }}
{{- end }}
""")
        run = local_helm.command

        def fake_git(args, stdin=""):
            if args[0] != "git":
                return run(args, stdin)
            if "rev-parse" in args:
                return "def5678" if args[2].endswith("/config") else "abc1234"
            return ""

        with patch("local_helm.command", side_effect=fake_git):
            plan = self.plan()
        row = plan["applications"][0]
        self.assertEqual(len(row["comparison"]["removed"]), 6)
        self.assertEqual(len(row["comparison"]["added"]), 6)
        variant = row["fullnameOverrideComparison"]
        self.assertEqual(variant["removed"] + variant["added"], [])
        self.assertEqual(len(variant["changedSelectors"]), 4)
        self.assertIn("Essai avec fullnameOverride", markdown(plan))
        self.assertNotIn("replicaCount", json.dumps(plan))

    def test_wrong_revision(self):
        with patch("local_helm.command", return_value="other"):
            with self.assertRaisesRegex(local_helm.RenderError, "Révision"):
                self.plan()

    def test_dirty_chart(self):
        (self.root / "chart").mkdir()
        with patch("local_helm.command", side_effect=["abc1234", " M chart/values.yaml"]):
            with self.assertRaisesRegex(local_helm.RenderError, "modifications"):
                self.plan()

    def test_unsupported_helm_options(self):
        self.app["spec"]["sources"][0]["helm"]["parameters"] = [{"name": "a", "value": "CANARY"}]
        with self.assertRaisesRegex(local_helm.RenderError, "Options de source"):
            self.plan()

    def test_paths(self):
        for path in ("../private", "/tmp/file", "https://example.invalid/values"):
            with self.subTest(path=path), self.assertRaises(local_helm.RenderError):
                local_helm.local_path(self.root, path)

    def test_failure_does_not_echo_stderr(self):
        failure = local_helm.subprocess.CalledProcessError(1, ["helm"], stderr="CANARY")
        with patch("subprocess.run", side_effect=failure):
            with self.assertRaises(local_helm.RenderError) as error:
                local_helm.command(["helm", "template"], "CANARY")
        self.assertNotIn("CANARY", str(error.exception))

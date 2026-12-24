import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts import collect_k3 as k3


class CollectorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = self.root / "output"
        self.env = dict(platform_id="k3", board_revision="test", gpu="none", gpu_driver="none")
        source = self.root / "fixture"
        source.write_text("fixture")
        self.profile = dict(project_id="craft64", guest_isa="aarch64",
                            suite_id="craft64-aarch64-upstream", suite_version="c5f00583",
                            workload_id="craft64-coremark", project_version="a" * 40,
                            software="CoreMark", software_version="test", run_mode="jit",
                            input=str(source), input_sha256=k3.digest(source),
                            assets={"/bin/true": k3.digest(Path("/bin/true"))},
                            repeat_count=2, warmup_count=1, timeout_s=5,
                            reset=["/bin/true"], translated=["/bin/true"], native=["/bin/true"],
                            aggregation="median", governor="performance", max_start_millicelsius=50000)

    def test_workflow_never_runs_on_pull_requests(self):
        workflow = yaml.load((k3.ROOT / ".github/workflows/k3.yml").read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow["on"]), {"workflow_dispatch", "schedule"})
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        self.assertIn("refs/heads/main", workflow["jobs"]["collect"]["if"])

    @patch.object(k3, "sample")
    def test_serial_warmup_and_paired_native_samples(self, sample):
        k3.collect(self.profile, self.env, {}, self.output)
        self.assertEqual([call.args[1] for call in sample.call_args_list],
                         ["reset", "warmup-1-translated", "warmup-1-native",
                          "repeat-1-translated", "repeat-1-native",
                          "repeat-2-translated", "repeat-2-native"])
        self.assertIn(k3.digest(self.output / "run.json"), (self.output / "SHA256SUMS").read_text())

    @patch.object(k3, "telemetry", return_value={"governor": {}, "frequency": {}, "temperature": {}})
    def test_failure_preserves_logs_and_checksums(self, telemetry):
        with self.assertRaisesRegex(RuntimeError, "governor"):
            k3.collect(self.profile, self.env, {}, self.output)
        info = json.loads((self.output / "warmup-1-translated/sample.json").read_text())
        self.assertIn("governor", info["error"])
        self.assertIn("reset/stderr", (self.output / "SHA256SUMS").read_text())

    @patch.object(k3, "sample")
    def test_refuses_changed_input_before_any_workload(self, sample):
        self.profile["input_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "checksum"):
            k3.collect(self.profile, self.env, {}, self.output)
        self.assertEqual(sample.call_count, 1)

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class StartupTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.calls = self.root / "calls"
        self.marker_dir = self.root / "lib" / "containerlab"
        self.log = self.root / "startup.log"
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for command in ("apt-get", "systemctl"):
            mock = bin_dir / command
            mock.write_text(
                "#!/bin/bash\n"
                f'echo "{command} $*" >> "$CALLS"\n'
                'if [ "${FAIL_APT:-0}" = 1 ] && [ "$1" = upgrade ]; then exit 1; fi\n'
            )
            mock.chmod(0o755)
        self.env = os.environ | {
            "PATH": f"{bin_dir}:{os.environ['PATH']}",
            "CALLS": str(self.calls),
        }

    def run_startup(self, fail_apt=False, fail_hook=False):
        template = (ROOT / "startup.sh.tftpl").read_text()
        script = (
            template.replace("${first_boot_script}", (ROOT / "userdata.sh").read_text())
            .replace(
                "${every_boot_script}",
                (ROOT / "every-boot.sh").read_text()
                + '\necho every-boot >> "$CALLS"\n'
                + 'if [ "$FAIL_HOOK" = 1 ]; then exit 1; fi\n',
            )
            .replace("/var/lib/containerlab", str(self.marker_dir))
            .replace("/var/log/containerlab-startup.log", str(self.log))
        )
        return subprocess.run(
            ["bash"], input=script, text=True, capture_output=True,
            env=self.env | {
                "FAIL_APT": "1" if fail_apt else "0",
                "FAIL_HOOK": "1" if fail_hook else "0",
            },
        )

    def test_successful_first_boot_is_not_repeated(self):
        first = self.run_startup()
        second = self.run_startup()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertTrue((self.marker_dir / "provisioned").is_file())
        self.assertEqual(
            self.calls.read_text().splitlines(),
            [
                "apt-get update",
                "apt-get upgrade -y",
                "apt-get install -y nginx",
                "systemctl enable --now nginx",
                "every-boot",
                "every-boot",
            ],
        )
        log = self.log.read_text()
        self.assertIn("First-time provisioning completed.", log)
        self.assertIn("First-time provisioning already completed.", log)
        self.assertEqual(log.count("Every-boot script completed."), 2)

    def test_failure_is_reported_and_retried_on_next_boot(self):
        first = self.run_startup(fail_apt=True)
        self.assertNotEqual(first.returncode, 0)
        self.assertFalse((self.marker_dir / "provisioned").exists())
        self.assertEqual(self.calls.read_text().splitlines()[-1], "every-boot")
        self.assertIn("First-time provisioning failed", self.log.read_text())

        second = self.run_startup()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertTrue((self.marker_dir / "provisioned").is_file())
        self.assertEqual(self.calls.read_text().splitlines().count("apt-get update"), 2)

    def test_marker_failure_does_not_skip_every_boot(self):
        self.marker_dir.parent.mkdir()
        self.marker_dir.touch()
        result = self.run_startup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls.read_text().splitlines()[-1], "every-boot")
        self.assertIn("Failed to record successful", self.log.read_text())

    def test_every_boot_failure_is_reported_without_repeating_provisioning(self):
        first = self.run_startup(fail_hook=True)
        self.assertNotEqual(first.returncode, 0)
        self.assertTrue((self.marker_dir / "provisioned").is_file())
        self.assertIn("Every-boot script failed.", self.log.read_text())
        second = self.run_startup()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.calls.read_text().splitlines().count("apt-get update"), 1)

    def test_log_write_failure_is_reported(self):
        self.log = self.root / "missing" / "startup.log"
        result = self.run_startup()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("tee:", result.stderr)


if __name__ == "__main__":
    unittest.main()

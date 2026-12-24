"""Exercise the published monitor with synthetic data and no host or network calls."""
import io
import json
import runpy
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "cwl-mail-health.py"
SERVICES = "admin antispam front imap oletools redis resolver smtp webmail".split()
PING = "https://hc-ping.com/offline-test"


class HealthTests(unittest.TestCase):
    def probe(self, *, missing=None, unhealthy=None, used=10, queue=(), fail=None,
              url=PING, response=200):
        def command(args, **kwargs):
            if args[0] == fail:
                raise subprocess.CalledProcessError(1, args)
            if "ps" in args:
                rows = ({"Service": name, "State": "running",
                         "Health": "unhealthy" if name == unhealthy else "healthy"}
                        for name in SERVICES if name != missing)
            elif "postqueue" in args:
                rows = queue
            else:
                rows = ()
            return SimpleNamespace(stdout="\n".join(json.dumps(row) for row in rows))

        output = io.StringIO()
        with (
            patch("subprocess.run", side_effect=command),
            patch("shutil.disk_usage", return_value=SimpleNamespace(used=used, total=100)),
            patch("time.time", return_value=100000),
            patch.object(Path, "read_text", return_value=url),
            patch("urllib.request.urlopen") as send,
            redirect_stdout(output),
            self.assertRaises(SystemExit) as exit_status,
        ):
            send.return_value.__enter__.return_value.status = response
            runpy.run_path(str(SCRIPT))
        self.assertNotIn(url, output.getvalue())
        request = send.call_args.args[0] if send.called else None
        return exit_status.exception.code, request

    def test_healthy_at_queue_limit(self):
        code, request = self.probe(used=79, queue=[{"queue_name": "active"}] * 20)
        self.assertEqual((code, request.full_url, request.data), (0, PING, b"All checks passed"))

    def test_container_problems(self):
        for option in ("missing", "unhealthy"):
            with self.subTest(option=option):
                code, request = self.probe(**{option: "smtp"})
                self.assertEqual((code, request.full_url), (1, PING + "/fail"))
                self.assertIn(b"smtp", request.data)

    def test_capacity_and_queue_thresholds(self):
        for options, reason in [
            ({"used": 80}, b"Disk usage high"),
            ({"queue": [{}] * 21}, b"exceeds 20"),
            ({"queue": [{"queue_name": "deferred", "arrival_time": 78399}]}, b"6 hours"),
        ]:
            with self.subTest(reason=reason):
                code, request = self.probe(**options)
                self.assertEqual((code, request.full_url), (1, PING + "/fail"))
                self.assertIn(reason, request.data)

    def test_failed_certificate_or_timer_probe(self):
        for cmd in ("openssl", "systemctl"):
            with self.subTest(cmd=cmd):
                code, request = self.probe(fail=cmd)
                self.assertEqual((code, request.full_url), (1, PING + "/fail"))

    def test_invalid_destination_is_never_contacted(self):
        self.assertEqual(self.probe(url="https://example.invalid/test"), (1, None))

    def test_failed_heartbeat_returns_error(self):
        self.assertEqual(self.probe(response=503)[0], 1)

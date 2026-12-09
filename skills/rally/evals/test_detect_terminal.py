"""Run with python3 -B -m unittest discover -s skills/rally/evals."""

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "detect-terminal.py"
spec = importlib.util.spec_from_file_location("terminal_detector", SCRIPT)
detector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(detector)


class DetectTerminalTests(unittest.TestCase):
    def test_backend_markers_through_cli(self):
        cases = [
            ({"REX_BLOCK": "block:example"}, "rex"),
            ({"HERDR_ENV": "1", "HERDR_PANE_ID": "w1:p1"}, "herdr"),
            ({"HC_TERMINAL_ID": "t7"}, "herdr-desktop"),
            ({"TMUX": "/tmp/mux.sock,55,0", "TMUX_PANE": "%0"}, "tmux"),
            ({"ZELLIJ_SESSION_NAME": "example", "ZELLIJ_PANE_ID": "0"}, "zellij"),
            ({"ZELLIJ_SESSION_ID": "abcdef123456"}, "zellij"),
        ]
        for env, backend in cases:
            with self.subTest(backend=backend, markers=list(env)):
                output = subprocess.check_output([sys.executable, SCRIPT], env=env)
                result = json.loads(output)
                self.assertEqual(
                    (result["status"], result["terminal"]), ("candidate", backend)
                )
                self.assertEqual(set(result["markers"][backend]), set(env))

    def test_settings_and_installed_programs_do_not_pick_a_terminal(self):
        env = {
            "PATH": str(SCRIPT.parent),
            "TERM": "tmux-256color",
            "TERM_PROGRAM": "Rex",
            "REX_BIN_DIR": "/bin",
            "HERDR_APP_HOME": "/tmp",
        }
        self.assertEqual(detector.detect(env)["status"], "unidentified")

    def test_shared_process_never_claims_a_pane(self):
        result = detector.detect({"REX_BLOCK": "other-conversation"}, shared_host=True)
        self.assertEqual(result["status"], "shared-host")
        self.assertIsNone(result["terminal"])

    def test_nested_session_uses_nearest_server(self):
        cases = [
            ("/usr/bin/tmux", "TMUX_PANE", "tmux"),
            ("tmux: server", "TMUX_PANE", "tmux"),
            ("/opt/Rex Server.app/Contents/MacOS/rex", "REX_BLOCK", "rex"),
            ("/usr/local/bin/hc", "HC_TERMINAL_ID", "herdr-desktop"),
            ("/usr/bin/herdr", "HERDR_PANE_ID", "herdr"),
        ]
        for executable, marker, expected in cases:
            with self.subTest(executable=executable):
                env = {"ZELLIJ_PANE_ID": "0", marker: "inner"}
                rows = ["25 /bin/zsh", f"18 {executable}", "9 /bin/zellij"]
                replies = [subprocess.CompletedProcess([], 0, row) for row in rows]
                with (
                    patch.object(detector.os, "getppid", return_value=42),
                    patch.object(detector.subprocess, "run", side_effect=replies) as ps,
                ):
                    self.assertEqual(detector.detect(env)["terminal"], expected)
                    self.assertEqual(ps.call_count, 2)

    def test_conflicting_markers_without_ancestry_remain_ambiguous(self):
        env = {"TMUX_PANE": "%1", "HERDR_PANE_ID": "w1:p1"}
        with patch.object(detector.subprocess, "run", side_effect=PermissionError):
            result = detector.detect(env)
        self.assertEqual(result["status"], "ambiguous")
        self.assertIsNone(result["terminal"])


if __name__ == "__main__":
    unittest.main()

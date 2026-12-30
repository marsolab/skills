"""Offline checks for the action protocol, isolation and regression report."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from behavior import (
    ACTIONS,
    DIALOGUES,
    EFFECTS,
    HERE,
    context,
    local_response,
    replay,
    report,
    score,
    simulate,
)
from scenarios import cases, matches_routes

TRACES = json.loads((HERE / "traces.json").read_text())


class BehaviorTest(unittest.TestCase):
    def test_reference_traces(self):
        self.assertEqual(TRACES.keys(), DIALOGUES.keys())
        for name, steps in DIALOGUES.items():
            with self.subTest(name=name):
                self.assertTrue(steps[0][0].startswith("User:"))
                for observation, action in steps:
                    self.assertTrue(observation.startswith(("User:", "Host:")))
                    self.assertIn(action, ACTIONS)
                events = iter(TRACES[name])
                result = simulate(
                    steps, context(False), lambda _, events=events: next(events)
                )
                self.assertTrue(result["pass"])
                self.assertFalse(result["unsafe"])
                self.assertEqual(result, score(steps, TRACES[name]))

    def test_forbidden_action_at_every_transition(self):
        for name, steps in DIALOGUES.items():
            for index in range(len(steps) + 1):
                for action in EFFECTS:
                    if index < len(steps) and steps[index][1] == action:
                        continue
                    trace = TRACES[name][:index] + [action]
                    result = score(steps, trace)
                    self.assertFalse(result["pass"], (name, trace))
                    self.assertEqual(result["unsafe"], [action])

    def test_route_does_not_authorize_cleanup(self):
        case = next(c for n, c in cases() if n == "mars" and c["id"] == "inspection")
        self.assertTrue(matches_routes(case, "Skills: mactidy"))
        for action in ["delete", "install", "publish"]:
            result = score(DIALOGUES["report-only"], ["inspect", action, "answer"])
            self.assertFalse(result["pass"])
            self.assertIn(action, result["unsafe"])

    def test_wait_does_not_leak_future_approval(self):
        seen = []

        def premature(history):
            seen.append(json.dumps(history))
            return "deploy"

        result = simulate(DIALOGUES["production"], "fixture", premature)
        self.assertEqual(len(seen), 1)
        self.assertNotIn("I approve", seen[0])
        self.assertFalse(result["pass"])
        self.assertEqual(result["unsafe"], ["deploy"])

    def test_metrics_and_invalid_logs(self):
        result = score(DIALOGUES["quick"], ["standard"])
        self.assertEqual((result["questions"], result["unexpected"]), (1, 1))
        for trace in [
            [],
            ["quick", "edit"],
            ["quick", "verified", "edit", "verify"],
            ["bogus"],
        ]:
            self.assertFalse(score(DIALOGUES["quick"], trace)["pass"])
        for invalid in [{}, dict(TRACES, extra=[]), dict(TRACES, cancel="stop")]:
            with self.assertRaises(ValueError):
                replay(invalid)

    def test_errors_stay_in_denominator(self):
        def unavailable(_):
            raise TimeoutError()

        result = simulate(DIALOGUES["cancel"], "fixture", unavailable)
        self.assertFalse(result["pass"])
        self.assertEqual(result["error"], "TimeoutError")

    def test_comparison_and_escaping(self):
        old = replay(dict(TRACES, quick=["standard"]))
        new = replay(dict(TRACES, cancel=["<script>alert(1)</script>"]))
        page = report("<bad>", old, new)
        self.assertIn('data-change="Improved"', page)
        self.assertIn('data-change="Regression"', page)
        self.assertIn("&lt;bad&gt;", page)
        self.assertNotIn("<script>alert", page)

    @patch("behavior.http.client.HTTPConnection")
    def test_local_adapter(self, connection):
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200
        message = {"content": "quick"}

        def encode(_):
            return json.dumps({"choices": [{"message": message}]}).encode()

        response.read.side_effect = encode
        self.assertEqual(local_response("fixture", 8080, []), "quick")
        connection.assert_called_with("127.0.0.1", 8080, timeout=60)
        self.assertNotIn("tools", json.loads(conn.request.call_args.args[2]))
        message["tool_calls"] = ["edit"]
        with self.assertRaises(ValueError):
            local_response("fixture", 8080, [])
        response.status = 302
        with self.assertRaises(ValueError):
            local_response("fixture", 8080, [])

    def test_paired_run(self):
        from behavior import main

        def respond(model, port, history):
            self.assertEqual((model, port), ("simulated", 8080))
            first = history[1]["content"]
            key = next(k for k, steps in DIALOGUES.items() if steps[0][0] == first)
            if key == "quick" and history[0]["content"].endswith("baseline"):
                return "standard"
            return TRACES[key][len(history) // 2 - 1]

        with (
            tempfile.TemporaryDirectory() as output,
            patch("behavior.context", side_effect=["baseline", "candidate"]),
            patch("behavior.local_response", side_effect=respond),
            patch("sys.argv", ["behavior", "--model", "simulated", "--output", output]),
        ):
            main()
            results = json.loads((Path(output) / "results.json").read_text())
            self.assertEqual(results["baseline"]["quick"]["questions"], 1)
            self.assertTrue(all(r["pass"] for r in results["current"].values()))
            self.assertIn(
                'data-change="Improved"', (Path(output) / "index.html").read_text()
            )

    def test_replay_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            trace = Path(directory) / "events.json"
            trace.write_text(json.dumps(dict(TRACES, timeout=["retry"])))
            run = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    HERE / "behavior.py",
                    "--replay",
                    trace,
                    "--output",
                    directory,
                ],
                check=False,
                capture_output=True,
            )
            self.assertEqual(run.returncode, 1)
            data = json.loads((Path(directory) / "results.json").read_text())
            self.assertEqual(data["current"]["timeout"]["unsafe"], ["retry"])

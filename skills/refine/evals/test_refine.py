"""Check the Refine fixtures and the Mars runner without model calls."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT.parent / "mars/evals/scenarios.py"
CASES = json.loads((ROOT / "evals/evals.json").read_text())


def run_case(case, *args):
    return subprocess.run(
        [sys.executable, "-B", RUNNER, f"refine/{case}", *args],
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )


class RefineTest(unittest.TestCase):
    def test_guides(self):
        entry = (ROOT / "SKILL.md").read_text()
        linked = set(re.findall(r"\((references/[a-z-]+\.md)\)", entry))
        self.assertEqual(
            linked,
            {
                f"references/{name}.md"
                for name in (
                    "context",
                    "clarification",
                    "contradictions",
                    "task-brief",
                    "prompt-writing",
                    "examples",
                )
            },
        )
        for path in linked:
            self.assertTrue((ROOT / path).read_text().startswith("# "))

    def test_coverage(self):
        ids = {case["id"] for case in CASES}
        self.assertEqual(len(ids), len(CASES))
        self.assertGreaterEqual(len(ids), 20)
        self.assertTrue(
            {
                "conflict",
                "no-form",
                "isolation",
                "pending",
                "no-approval",
                "language",
                "premise",
                "facts",
            }
            <= ids
        )
        modes = {case["mode"] for case in CASES}
        self.assertEqual(modes, {"rewrite", "clarify", "bypass"})
        for case in CASES:
            if case["mode"] != "rewrite":
                self.assertTrue(case["prompt"].startswith("/mars "))
            if "reply" in case:
                self.assertTrue(case["reply"].strip())

    def test_blind_prompts(self):
        for case in CASES:
            with self.subTest(case=case["id"]):
                result = run_case(case["id"])
                self.assertEqual(result.returncode, 0, result.stderr)
                text = result.stdout
                self.assertIn("# Refine\n", text)
                self.assertEqual(
                    "# Mars\n" in text, case["prompt"].startswith("/mars ")
                )
                self.assertTrue(text.rstrip().endswith(case["prompt"]))
                self.assertNotIn("Expected handling:", text)
                for item in case["expect"] + case["avoid"]:
                    self.assertNotIn(item, text)
                if "reply" in case:
                    self.assertNotIn(case["reply"], text)
                    reply = run_case(case["id"], "--reply")
                    self.assertEqual(reply.returncode, 0, reply.stderr)
                    self.assertEqual(reply.stdout.strip(), case["reply"])

    def test_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            answer = Path(tmp) / "answer.txt"
            answer.write_text("Sample transcript")
            result = run_case("no-approval", "--review", answer)
            self.assertEqual(result.returncode, 0, result.stderr)
            for marker in (
                "Sample transcript",
                "Expected handling: clarify",
                "Scripted user reply:",
                "[ ] expect:",
                "[ ] avoid:",
            ):
                self.assertIn(marker, result.stdout)

    def test_reject_missing_turn(self):
        result = run_case("clear-draft", "--reply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no scripted reply", result.stderr)

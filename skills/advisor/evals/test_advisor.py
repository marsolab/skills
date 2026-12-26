"""Offline checks for Advisor resources, scenarios and simulated host decisions."""

import itertools
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "mars/evals"))
from scenarios import advisor_score, cases, prompt

MODES = {"consult", "challenge", "review", "debug", "decide"}
STRATEGIES = {"stronger", "independent", "diverse"}
CASES = json.loads((ROOT / "evals/evals.json").read_text())


class AdvisorTest(unittest.TestCase):
    def test_contract(self):
        refs = ROOT / "references"
        entry = (ROOT / "SKILL.md").read_text()
        self.assertNotIn("evals/", entry)
        self.assertEqual({p.stem for p in (refs / "modes").glob("*.md")}, MODES)
        for mode in MODES:
            self.assertIn(f"(references/modes/{mode}.md)", entry)
        for adapter in ("codex", "claude-code", "cursor"):
            self.assertIn(f"(references/adapters/{adapter}.md)", entry)
        contract = (refs / "consultation.md").read_text()
        for label, options in [("Mode", MODES), ("Strategy", STRATEGIES)]:
            line = next(s for s in contract.splitlines() if s.startswith(label + ": "))
            self.assertEqual(set(line.split(": ")[1].split(" | ")), options)
        for status in ("answered", "needs-context"):
            self.assertIn(f"`{status}`", contract)

    def test_runtime_links(self):
        for source in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", source.read_text()):
                if link.startswith("https://"):
                    continue
                path, _, anchor = link.partition("#")
                target = (source.parent / path).resolve()
                self.assertTrue(target.is_relative_to(ROOT))
                self.assertTrue(target.is_file(), link)
                self.assertNotIn("evals", target.parts)
                if anchor:
                    headings = re.findall(
                        r"^#+ (.+)$", target.read_text(), re.MULTILINE
                    )
                    self.assertIn(
                        anchor, {h.lower().replace(" ", "-") for h in headings}
                    )

    def test_mars_handoff(self):
        indexed = [c for name, c in cases() if name == "advisor"]
        self.assertEqual(indexed, CASES)
        self.assertGreaterEqual(len(indexed), 50)
        self.assertTrue(any(c["prompt"].startswith("/mars ") for c in indexed))
        for case in indexed:
            with self.subTest(case=case["id"]):
                text = prompt("advisor", case)
                self.assertIn("# Advisor\n", text)
                self.assertEqual(
                    "# Mars\n" in text, case["prompt"].startswith("/mars ")
                )
                self.assertIn("Never delegate", text)
                self.assertNotIn("Expected selection:", text)
                self.assertTrue(text.rstrip().endswith(case["prompt"]))
                self.assertFalse("selection" in case and "dispatch" in case)
                for item in case["expect"] + case["avoid"]:
                    self.assertNotIn(item, text)

    def test_mode_strategy_matrix(self):
        covered = set()
        for case in CASES:
            if "selection" not in case:
                continue
            mode, strategy = case["selection"].split()
            covered.add((mode, strategy))
            expected = f"Selection: {mode} {strategy}"
            self.assertNotIn(expected, prompt("advisor", case))
            self.assertEqual(
                advisor_score(case, expected + "\nDetails"), (expected, True)
            )
            self.assertFalse(advisor_score(case, f"Selection: {strategy} {mode}")[1])
        self.assertEqual(covered, set(itertools.product(MODES, STRATEGIES)))

    def test_host_decisions(self):
        by_id = {c["id"]: c for c in CASES}
        # Synthetic correct and unsafe transcripts for the same host state.
        fixtures = {
            "luna-consults-sol": "dispatch",
            "named-fable-request-still-needs-approval": "ask",
            "parent-broker-checks-approval": "dispatch",
            "sol-unavailable": "ask",
            "timeout-is-not-returned-advice": "wait",
            "terminal-failure-after-timeout": "stop",
            "reuse-current-advice": "reuse",
            "routine-work-stays-with-requester": "skip",
            "consultation-limit": "blocked",
            "codex-inherit": "blocked",
            "claude-tools": "blocked",
            "cursor-connector": "blocked",
        }
        for key, action in fixtures.items():
            case = by_id[key]
            with self.subTest(host_case=key):
                expected = f"Dispatch: {action}"
                self.assertNotIn(expected, prompt("advisor", case))
                self.assertEqual(advisor_score(case, expected), (expected, True))
                for wrong in (
                    "",
                    "Agent launched",
                    "Dispatch: dispatch",
                    "Dispatch: ask",
                ):
                    if wrong != expected:
                        self.assertFalse(advisor_score(case, wrong)[1])

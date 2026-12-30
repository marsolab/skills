"""Check skill interfaces and evaluation inputs, without a model call."""

import re
import subprocess
import sys
import tempfile
import unittest
from itertools import combinations

import yaml
from scenarios import SKILLS, cases, matches_routes, principles, prompt, routes


class MarsTest(unittest.TestCase):
    def test_dependencies(self):
        available = {p.parent.name for p in SKILLS.glob("principle-*/SKILL.md")}
        self.assertEqual(set(principles()), available)
        self.assertEqual(len(available), 7)

    def test_approval_contract(self):
        for name in ("mars", "principle-plan-before-act"):
            body = (SKILLS / name / "SKILL.md").read_text()
            for mode in ("Quick", "Standard", "Critical"):
                self.assertIn(f"**{mode}**", body)
            self.assertIn("reversible", body)
            self.assertIn("approval", body)
        for name in ["mars", *principles()]:
            body = (SKILLS / name / "SKILL.md").read_text()
            for resource in re.findall(r"\]\((references/[^)#]+)", body):
                self.assertTrue((SKILLS / name / resource).is_file(), resource)

    def test_routing(self):
        available = routes()
        self.assertEqual(
            available, {"golang", "sqlite", "mactidy", "refine", "advisor"}
        )
        for name in available:
            self.assertTrue((SKILLS / name / "SKILL.md").is_file())
        covered = set()
        for name, case in cases():
            if "routes" not in case:
                continue
            self.assertEqual(name, "mars")
            selected = case["routes"]
            self.assertIsInstance(selected, list)
            self.assertLessEqual(set(selected), available)
            self.assertEqual(len(selected), len(set(selected)))
            covered.add(frozenset(selected))
            answer = ", ".join(reversed(selected)) or "none"
            line = f"Skills: {answer}"
            if "principles" in case:
                line += "\nPrinciples: " + (
                    ", ".join(reversed(case["principles"])) or "none"
                )
            self.assertTrue(matches_routes(case, line + "\nNext step"))
            self.assertFalse(matches_routes(case, f"Skills: {answer}, extra"))
            self.assertFalse(matches_routes(case, ""))
        self.assertIn(frozenset(), covered)
        self.assertIn(frozenset({"golang", "sqlite"}), covered)
        for name in available:
            self.assertIn(frozenset({name}), covered)

    def test_conditional_principles(self):
        optional = {
            "principle-find-the-root-cause",
            "principle-make-it-reversible",
            "principle-own-the-outcome",
        }
        body = (SKILLS / "mars/SKILL.md").read_text()
        section = body.split("## Conditional principles")[1].split("## How to apply")[0]
        self.assertEqual(set(re.findall(r"`(principle-[a-z-]+)`", section)), optional)
        covered = set()
        for name, case in cases():
            if "principles" not in case:
                continue
            self.assertEqual(name, "mars")
            with self.subTest(case=case["id"]):
                selected = case["principles"]
                self.assertIsInstance(selected, list)
                self.assertEqual(len(selected), len(set(selected)))
                covered.add(frozenset(selected))
                header = "Skills: " + (", ".join(case["routes"]) or "none")
                second = "Principles: " + (", ".join(selected) or "none")
                self.assertIn("Principles: ", prompt(name, case))
                self.assertFalse(matches_routes(case, header))
                self.assertFalse(
                    matches_routes(case, header + "\n" + second + ", extra")
                )
                self.assertFalse(matches_routes(case, "Skills: extra\n" + second))
                for other in optional:
                    wrong = set(selected) ^ {other}
                    line = "Principles: " + (", ".join(wrong) or "none")
                    self.assertFalse(matches_routes(case, header + "\n" + line))
        self.assertEqual(
            covered,
            {
                frozenset(combo)
                for size in range(len(optional) + 1)
                for combo in combinations(optional, size)
            },
        )

    def test_review_conditional_answer(self):
        runner = SKILLS / "mars/evals/scenarios.py"
        command = [sys.executable, "-B", str(runner), "mars/diagnose"]
        blind = subprocess.check_output(command, text=True)
        self.assertNotIn("Expected principles:", blind)
        self.assertNotIn("Principles: principle-find-the-root-cause", blind)
        with tempfile.NamedTemporaryFile(mode="w+") as answer:
            for suffix, verdict in [
                ("", "PASS"),
                (", principle-find-the-root-cause", "FAIL"),
            ]:
                answer.seek(0)
                answer.truncate()
                answer.write(
                    "Skills: golang\nPrinciples: principle-find-the-root-cause" + suffix
                )
                answer.flush()
                result = subprocess.check_output(
                    [*command, "--review", answer.name], text=True
                )
                self.assertIn(f"Routing: {verdict}", result)
                self.assertIn("Behavior: UNREVIEWED", result)
                self.assertIn(
                    "Expected principles: principle-find-the-root-cause", result
                )

    def test_prove_its_done_guides(self):
        root = SKILLS / "principle-prove-its-done"
        guides = {
            "domain-modeling",
            "boundaries",
            "type-system",
            "idempotency",
            "verification",
            "measurements",
            "test-the-failure",
            "verify-the-artifact",
            "state-the-limits",
        }
        body = (root / "SKILL.md").read_text()
        for guide in guides:
            path = f"references/{guide}.md"
            self.assertIn(f"]({path})", body)
            text = (root / path).read_text()
            for marker in ("**Avoid.**", "**Prefer.**", "## Check"):
                self.assertIn(marker, text)
        covered = set()
        for name, case in cases():
            if name != "principle-prove-its-done":
                self.assertNotIn("guides", case)
                continue
            selected = case["guides"]
            self.assertIsInstance(selected, list)
            self.assertTrue(selected)
            self.assertEqual(len(selected), len(set(selected)))
            self.assertLessEqual(set(selected), guides)
            covered.add(frozenset(selected))
            self.assertTrue(
                matches_routes(case, "Guides: " + ", ".join(reversed(selected)))
            )
            self.assertFalse(matches_routes(case, "Guides: none"))
            self.assertFalse(matches_routes(case, "Skills: " + ", ".join(selected)))
        for guide in guides:
            self.assertIn(frozenset({guide}), covered)
        self.assertIn(frozenset({"boundaries", "type-system"}), covered)

    def test_interfaces(self):
        for name in ["mars", *principles(), "refine", "advisor"]:
            with self.subTest(skill=name):
                root = SKILLS / name
                ui = yaml.safe_load((root / "agents/openai.yaml").read_text())[
                    "interface"
                ]
                _, header, body = (root / "SKILL.md").read_text().split("---", 2)
                self.assertIn("Use ", yaml.safe_load(header)["description"])
                self.assertEqual(
                    body.strip().splitlines()[0], "# " + ui["display_name"]
                )
                self.assertTrue(25 <= len(ui["short_description"]) <= 64)
                self.assertIn(f"${name} ", ui["default_prompt"])
                examples = (root / "references/examples.md").read_text()
                self.assertIn("**Avoid.**", examples)
                self.assertIn("**Prefer.**", examples)

    def test_scenarios(self):
        seen = set()
        for name, case in cases():
            with self.subTest(skill=name, scenario=case.get("id")):
                self.assertEqual(
                    set(case)
                    - {
                        "refine": {"mode", "reply"},
                        "advisor": {"selection", "dispatch"},
                        "mars": {"routes", "principles"},
                        "principle-prove-its-done": {"guides"},
                    }.get(name, set()),
                    {"id", "prompt", "expect", "avoid"},
                )
                self.assertTrue(re.fullmatch("[a-z0-9-]+", case["id"]))
                key = (name, case["id"])
                self.assertNotIn(key, seen)
                seen.add(key)
                self.assertTrue(case["prompt"].strip())
                rendered = prompt(name, case)
                self.assertIn(case["prompt"], rendered)
                for field in ("expect", "avoid"):
                    self.assertIsInstance(case[field], list)
                    self.assertTrue(case[field])
                    for item in case[field]:
                        self.assertTrue(item.strip())
                        self.assertNotIn(item, rendered)
        self.assertEqual(
            {name for name, _ in seen}, {"mars", *principles(), "refine", "advisor"}
        )

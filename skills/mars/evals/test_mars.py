"""Check skill interfaces and evaluation inputs, without a model call."""

import re
import unittest

import yaml
from scenarios import SKILLS, cases, principles, prompt


class MarsTest(unittest.TestCase):
    def test_dependencies(self):
        available = {p.parent.name for p in SKILLS.glob("principle-*/SKILL.md")}
        self.assertEqual(set(principles()), available)
        self.assertEqual(len(available), 4)

    def test_interfaces(self):
        for name in ["mars", *principles()]:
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
                self.assertEqual(set(case), {"id", "prompt", "expect", "avoid"})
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
        self.assertEqual({name for name, _ in seen}, {"mars", *principles()})

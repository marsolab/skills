"""Check what clients will actually install from the repository marketplace."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = "marsolab-skills"


class PluginDistributionTest(unittest.TestCase):
    def test_marketplace_and_uploads(self):
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        indexed = (
            subprocess.check_output(["git", "-C", ROOT, "ls-files", "-z", "skills"])
            .decode()
            .split("\0")
        )
        runtime = {
            p
            for p in indexed
            if p
            and (ROOT / p).is_file()
            and p.split("/")[2]
            in {"SKILL.md", "assets", "agents", "references", "scripts"}
        }
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            subprocess.run(
                [
                    sys.executable,
                    ROOT / "scripts/package_plugins.py",
                    "--output",
                    output,
                    "--bundle-version",
                    "1.0.42",
                ],
                check=True,
            )
            with ZipFile(output / "marsolab-marketplace.zip") as market:
                codex = json.loads(market.read(".agents/plugins/marketplace.json"))
                claude = json.loads(market.read(".claude-plugin/marketplace.json"))
                codex_paths = {p["name"]: p["source"]["path"] for p in codex["plugins"]}
                claude_paths = {p["name"]: p["source"] for p in claude["plugins"]}
                self.assertEqual(codex_paths, claude_paths)
                self.assertEqual(set(codex_paths), skills | {BUNDLE})
                self.assertEqual(
                    (codex["name"], claude["name"]), ("marsolab", "marsolab")
                )

                for name, source in codex_paths.items():
                    expected = skills if name == BUNDLE else {name}
                    if name == "mars":
                        expected.update(
                            {
                                "golang",
                                "sqlite",
                                "advisor",
                                "mactidy",
                                "refine",
                                "principle-plan-before-act",
                                "principle-keep-it-simple",
                                "principle-surgical-changes",
                                "principle-prove-its-done",
                                "principle-find-the-root-cause",
                                "principle-make-it-reversible",
                                "principle-own-the-outcome",
                            }
                        )
                        workflow = (ROOT / "skills/mars/SKILL.md").read_text()
                        for skill in expected - {"mars"}:
                            self.assertIn(f"`{skill}`", workflow)
                    version = "1.0.42"
                    if name != BUNDLE:
                        doc = (ROOT / "skills" / name / "SKILL.md").read_text()
                        version = yaml.safe_load(doc.split("---", 2)[1])["metadata"][
                            "version"
                        ]
                    for kind, manifest in (
                        ("plugin", "plugin.json"),
                        ("claude", ".claude-plugin/plugin.json"),
                    ):
                        with (
                            self.subTest(name=name, kind=kind),
                            ZipFile(output / f"{name}-{kind}.zip") as archive,
                        ):
                            entries = set(archive.namelist())
                            self.assertEqual(
                                {
                                    p.split("/")[1]
                                    for p in entries
                                    if p.startswith("skills/")
                                },
                                expected,
                            )
                            self.assertEqual(
                                {p for p in entries if p.endswith("plugin.json")},
                                {manifest},
                            )
                            metadata = json.loads(archive.read(manifest))
                            self.assertEqual(
                                (metadata["name"], metadata["version"]), (name, version)
                            )
                            if name in {"mars", "refine", "advisor"} or name.startswith(
                                "principle-"
                            ):
                                self.assertEqual(
                                    metadata["description"],
                                    yaml.safe_load(doc.split("---", 2)[1])[
                                        "description"
                                    ],
                                )
                                if kind == "plugin":
                                    ui = yaml.safe_load(
                                        archive.read(
                                            f"skills/{name}/agents/openai.yaml"
                                        )
                                    )["interface"]
                                    interface = metadata["extensions"]["com.openai"][
                                        "interface"
                                    ]
                                    self.assertEqual(
                                        interface["displayName"], ui["display_name"]
                                    )
                                    self.assertEqual(
                                        interface["shortDescription"],
                                        ui["short_description"],
                                    )
                                    self.assertEqual(
                                        interface["defaultPrompt"],
                                        [ui["default_prompt"]],
                                    )
                            self.assertEqual(
                                "mcpServers" in metadata,
                                kind == "claude" and "rally" in expected,
                            )
                            self.assertIn("scripts/skills-mcp.py", entries)
                            self.assertEqual(
                                {p for p in entries if p.startswith("skills/")},
                                {p for p in runtime if p.split("/")[1] in expected},
                            )
                            for path in entries:
                                self.assertEqual(
                                    archive.read(path),
                                    market.read(f"{source[2:]}/{path}"),
                                )
                                if path.startswith("skills/"):
                                    self.assertNotIn("evals", path.split("/"))
                                    self.assertEqual(
                                        archive.read(path), (ROOT / path).read_bytes()
                                    )
                                    executable = (
                                        archive.getinfo(path).external_attr >> 16
                                        & 0o111
                                    )
                                    self.assertEqual(
                                        executable, (ROOT / path).stat().st_mode & 0o111
                                    )
                            if "advisor" in expected:
                                entry = "skills/advisor/SKILL.md"
                                links = re.findall(
                                    r"\]\(([^)#]+)", archive.read(entry).decode()
                                )
                                for link in links:
                                    self.assertIn(f"skills/advisor/{link}", entries)
                            if "golang" in expected:
                                for resource in (
                                    "scripts/testing/run_tests.sh",
                                    "scripts/go-skill",
                                    "scripts/tool/go.mod",
                                    "scripts/tool/main.go",
                                    "assets/lint/standard.yml",
                                    "assets/lint/strict.yml",
                                ):
                                    self.assertIn(f"skills/golang/{resource}", entries)
                            if "mactidy" in expected:
                                self.assertIn(
                                    "skills/mactidy/scripts/mactidy-cli/Cargo.lock",
                                    entries,
                                )
                    self.assertEqual(
                        f"{source[2:]}/mcp.json" in market.namelist(),
                        "rally" in expected,
                    )


if __name__ == "__main__":
    unittest.main()

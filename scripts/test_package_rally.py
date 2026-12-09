"""Exercise the release artifacts through the same entry point used by CI."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import yaml

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "rally"


class RallyPackageTest(unittest.TestCase):
    def test_installable_archive_layouts(self):
        skill_bytes = (SKILL / "SKILL.md").read_bytes()
        version = yaml.safe_load(skill_bytes.decode().split("---", 2)[1])["metadata"][
            "version"
        ]
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            command = [
                sys.executable,
                REPO / "scripts/package-rally.py",
                "--output",
                destination,
            ]
            subprocess.run(command, check=True, capture_output=True)
            with (
                ZipFile(destination / f"rally-plugin-{version}.zip") as portable,
                ZipFile(destination / f"rally-claude-{version}.zip") as claude,
                ZipFile(
                    destination / f"rally-codex-marketplace-{version}.zip"
                ) as codex,
            ):
                for archive, manifest_name in (
                    (portable, "plugin.json"),
                    (claude, ".claude-plugin/plugin.json"),
                ):
                    self.assertIsNone(archive.testzip())
                    manifest = json.loads(archive.read(manifest_name))
                    self.assertEqual(
                        (manifest["name"], manifest["version"]), ("rally", version)
                    )
                    self.assertEqual(archive.read("skills/rally/SKILL.md"), skill_bytes)
                    self.assertEqual(
                        [p for p in archive.namelist() if p.endswith("plugin.json")],
                        [manifest_name],
                    )
                    for name in (
                        "scripts/rally-mcp.py",
                        "scripts/detect-terminal.py",
                        "scripts/discover-harnesses.py",
                        "references/herdr-workers.md",
                    ):
                        self.assertEqual(
                            archive.read(f"skills/rally/{name}"),
                            (SKILL / name).read_bytes(),
                        )
                self.assertEqual(
                    set(claude.namelist()) - {".claude-plugin/plugin.json"},
                    set(portable.namelist()) - {"plugin.json"},
                )
                manifest = json.loads(portable.read("plugin.json"))
                self.assertEqual(
                    manifest["$schema"],
                    "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                )
                interface = manifest["extensions"]["com.openai"]["interface"]
                for field in ("composerIcon", "logo"):
                    self.assertIn(
                        interface[field].removeprefix("./"), portable.namelist()
                    )
                catalog = json.loads(codex.read(".agents/plugins/marketplace.json"))
                plugin_dir = catalog["plugins"][0]["source"]["path"].removeprefix("./")
                native = json.loads(claude.read(".claude-plugin/plugin.json"))
                codex_mcp = json.loads(codex.read(f"{plugin_dir}/mcp.json"))
                for settings, root in (
                    (native, "${CLAUDE_PLUGIN_ROOT}"),
                    (codex_mcp, "${PLUGIN_ROOT}"),
                ):
                    server = settings["mcpServers"]["rally"]
                    self.assertEqual(server["command"], "uv")
                    launcher = server["args"][-1].removeprefix(f"{root}/")
                    self.assertIn(launcher, portable.namelist())
                self.assertNotIn("mcp.json", portable.namelist())
                for name in portable.namelist():
                    self.assertEqual(
                        codex.read(f"{plugin_dir}/{name}"), portable.read(name)
                    )
            first = {p.name: p.read_bytes() for p in destination.glob("*.zip")}
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(
                first, {p.name: p.read_bytes() for p in destination.glob("*.zip")}
            )


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build Rally's installable plugins from the portable skill."""

import argparse
import json
import stat
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "rally"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"


def json_bytes(value: dict) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def local_server(plugin_root: str) -> dict:
    return {
        "type": "stdio",
        "command": "uv",
        "args": ["run", "--script", f"{plugin_root}/skills/rally/scripts/rally-mcp.py"],
    }


def runtime_files() -> dict[str, bytes]:
    files = {"README.md": (ROOT / "docs" / "rally-plugin.md").read_bytes()}
    for path in sorted(SKILL.rglob("*")):
        relative = path.relative_to(SKILL)
        if any(
            part.startswith(".") or part == "__pycache__" for part in relative.parts
        ):
            continue
        if relative.parts[0] not in {
            "SKILL.md",
            "agents",
            "assets",
            "scripts",
            "references",
        }:
            continue
        if path.is_symlink():
            raise ValueError(f"Plugin resources must be regular files: {relative}")
        if path.is_file() and path.suffix not in {".pyc", ".pyo"}:
            files[f"skills/rally/{relative.as_posix()}"] = path.read_bytes()
    return files


def write_archive(target: Path, files: dict[str, bytes]) -> None:
    # A fixed timestamp and sorted entries give identical inputs identical ZIPs.
    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
        pending = Path(staging) / target.name
        with ZipFile(pending, "w") as archive:
            for name, contents in sorted(files.items()):
                info = ZipInfo(name)
                info.create_system = 3
                mode = 0o755 if name.endswith(".py") else 0o644
                info.external_attr = (stat.S_IFREG | mode) << 16
                archive.writestr(info, contents, compress_type=ZIP_DEFLATED)
        pending.replace(target)
    print(target)


def build(output: Path) -> None:
    files = runtime_files()
    header = files["skills/rally/SKILL.md"].decode().split("---", maxsplit=2)[1]
    metadata = yaml.safe_load(header)
    version = metadata["metadata"]["version"]
    manifest = {
        "name": metadata["name"],
        "version": version,
        "description": metadata["description"],
        "author": {"name": "Marsolab"},
    }
    interface = {
        "displayName": "Rally",
        "shortDescription": "Coordinate specialist agents",
        "longDescription": (
            "Choose available workers by capability and cost. On a connected "
            "computer, coordinate and verify their work in Rex, Herdr, tmux or "
            "Zellij. In hosted chats, prepare assignments using the tools available."
        ),
        "developerName": "Marsolab",
        "category": "Developer Tools",
        "defaultPrompt": [
            "Plan a change and select workers for implementation and independent review."
        ],
        "logo": "./skills/rally/assets/rally.svg",
        "composerIcon": "./skills/rally/assets/rally.svg",
    }
    portable = {
        **files,
        "plugin.json": json_bytes(
            {
                "$schema": SCHEMA,
                **manifest,
                "extensions": {"com.openai": {"interface": interface}},
            }
        ),
    }
    claude = {
        **files,
        ".claude-plugin/plugin.json": json_bytes(
            {**manifest, "mcpServers": {"rally": local_server("${CLAUDE_PLUGIN_ROOT}")}}
        ),
    }
    # The Codex CLI installs from a marketplace. The other clients take the
    # plugin itself, so their archives have exactly one manifest at the root.
    catalog = {
        "name": "rally-local",
        "interface": {"displayName": "Rally"},
        "plugins": [
            {
                "name": "rally",
                "source": {"source": "local", "path": "./plugins/rally"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Developer Tools",
            }
        ],
    }
    codex = {f"plugins/rally/{path}": data for path, data in portable.items()}
    codex["plugins/rally/mcp.json"] = json_bytes(
        {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
            "mcpServers": {"rally": local_server("${PLUGIN_ROOT}")},
        }
    )
    codex[".agents/plugins/marketplace.json"] = json_bytes(catalog)
    output.mkdir(parents=True, exist_ok=True)
    for variant, payload in (
        ("plugin", portable),
        ("claude", claude),
        ("codex-marketplace", codex),
    ):
        write_archive(output / f"rally-{variant}-{version}.zip", payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "rally")
    build(parser.parse_args().output)

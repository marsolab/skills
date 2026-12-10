#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build the versioned Rally release archives."""

import argparse
from pathlib import Path

from package_plugins import (
    ROOT,
    codex_catalog,
    packages,
    skill_files,
    skill_metadata,
    write_archive,
)


def build(output: Path) -> None:
    directory = ROOT / "skills/rally"
    metadata, _ = skill_metadata(directory)
    version = metadata["metadata"]["version"]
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
    portable, claude, codex = packages(
        "rally",
        version,
        metadata["description"],
        interface,
        {"README.md": ROOT / "docs/rally-plugin.md", **skill_files(directory)},
    )
    catalog = {f"plugins/rally/{p}": src for p, src in codex.items()}
    catalog[".agents/plugins/marketplace.json"] = codex_catalog(
        "rally-local", "Rally", ["rally"]
    )
    write_archive(output / f"rally-plugin-{version}.zip", portable)
    write_archive(output / f"rally-claude-{version}.zip", claude)
    write_archive(output / f"rally-codex-marketplace-{version}.zip", catalog)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/rally")
    build(parser.parse_args().output)

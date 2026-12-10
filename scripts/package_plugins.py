#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Package individual skills and the complete Marsolab collection."""

import argparse
import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = "marsolab-skills"
MARSTACK_MEMBERS = ("marstack-run", "marstack-verify", "rally")
SCHEMAS = "https://agent-plugins.org/schemas/1.0.0"
AUTHOR = {"name": "Marsolab"}
RUNTIME_DIRS = {"agents", "assets", "scripts", "references"}


def json_bytes(value: dict) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def skill_files(directory: Path) -> dict[str, Path]:
    """Preserve source paths and modes, pruning local build products before descent."""
    if directory.is_symlink():
        raise ValueError(f"Skill directories must be regular directories: {directory}")
    root = directory.parent.parent
    if (root / ".git").exists():
        index = subprocess.check_output(
            ["git", "-C", root, "ls-files", "-z", "--", directory.relative_to(root)]
        )
        files = {}
        for entry in os.fsdecode(index).split("\0"):
            if not entry:
                continue
            path = root / entry
            relative = path.relative_to(directory)
            if relative != Path("SKILL.md") and relative.parts[0] not in RUNTIME_DIRS:
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(
                directory.resolve()
            ):
                raise ValueError(f"Plugin resources must be regular files: {path}")
            if path.is_file():
                files[entry] = path
        if f"skills/{directory.name}/SKILL.md" not in files:
            raise ValueError(
                f"Stage {directory}/SKILL.md before packaging the new skill"
            )
        return files

    # Source ZIPs have no Git index. Skip build output when walking their files.
    files = {}
    for parent, dirs, names in os.walk(directory):
        folder = Path(parent)
        if folder == directory:
            dirs[:] = sorted(set(dirs) & RUNTIME_DIRS)
            names = ["SKILL.md"]
        dirs[:] = [
            d
            for d in dirs
            if not d.startswith(".")
            and d not in {"__pycache__", "target", "node_modules"}
        ]
        for name in [*dirs, *names]:
            path = folder / name
            if path.is_symlink():
                raise ValueError(f"Plugin resources must be regular files: {path}")
        for name in names:
            path = folder / name
            if not name.startswith(".") and path.suffix not in {".pyc", ".pyo"}:
                files[path.relative_to(directory.parent.parent).as_posix()] = path
    return files


def write_archive(target: Path, files: dict[str, bytes | Path]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
        pending = Path(staging) / target.name
        with ZipFile(pending, "w") as archive:
            for name, source in sorted(files.items()):
                info = ZipInfo(name)
                info.create_system = 3
                executable = isinstance(source, Path) and source.stat().st_mode & 0o111
                info.external_attr = (
                    stat.S_IFREG | (0o755 if executable else 0o644)
                ) << 16
                contents = source.read_bytes() if isinstance(source, Path) else source
                archive.writestr(info, contents, compress_type=ZIP_DEFLATED)
        pending.replace(target)


def rally_server(root: str) -> dict:
    return {
        "rally": {
            "type": "stdio",
            "command": "uv",
            "args": [
                "run",
                "--script",
                f"{root}/skills/rally/scripts/rally-mcp.py",
            ],
        }
    }


def packages(name: str, version: str, description: str, interface: dict, files: dict):
    manifest = {
        "name": name,
        "version": version,
        "description": description,
        "author": AUTHOR,
    }
    portable = {
        **files,
        "plugin.json": json_bytes(
            {
                "$schema": f"{SCHEMAS}/plugin.schema.json",
                **manifest,
                "extensions": {"com.openai": {"interface": interface}},
            }
        ),
    }
    native = dict(manifest)
    codex = dict(portable)
    if "skills/rally/SKILL.md" in files:
        native["mcpServers"] = rally_server("${CLAUDE_PLUGIN_ROOT}")
        codex["mcp.json"] = json_bytes(
            {
                "$schema": f"{SCHEMAS}/mcp.schema.json",
                "mcpServers": rally_server("${PLUGIN_ROOT}"),
            }
        )
    claude = {**files, ".claude-plugin/plugin.json": json_bytes(native)}
    return portable, claude, codex


def skill_metadata(directory: Path) -> tuple[dict, dict]:
    header = (directory / "SKILL.md").read_text().split("---", maxsplit=2)[1]
    skill = yaml.safe_load(header)
    ui = directory / "agents/openai.yaml"
    settings = (
        (yaml.safe_load(ui.read_text()) or {}).get("interface", {})
        if ui.exists()
        else {}
    )
    interface = {
        "displayName": settings.get("display_name", skill["name"]),
        "developerName": "Marsolab",
        "category": "Developer Tools",
    }
    if short := settings.get("short_description"):
        interface["shortDescription"] = short
    if prompt := settings.get("default_prompt"):
        interface["defaultPrompt"] = [prompt]
    if skill["name"] == "rally":
        icon = "./skills/rally/assets/rally.svg"
        interface.update(logo=icon, composerIcon=icon)
    return skill, interface


def codex_catalog(name: str, display: str, names: list[str]) -> bytes:
    return json_bytes(
        {
            "name": name,
            "interface": {"displayName": display},
            "plugins": [
                {
                    "name": plugin,
                    "source": {"source": "local", "path": f"./plugins/{plugin}"},
                    "policy": {
                        "installation": "AVAILABLE",
                        "authentication": "ON_INSTALL",
                    },
                    "category": "Developer Tools",
                }
                for plugin in names
            ],
        }
    )


def skill_package(directory: Path):
    metadata, interface = skill_metadata(directory)
    files = skill_files(directory)
    return packages(
        directory.name,
        metadata["metadata"]["version"],
        metadata["description"],
        interface,
        {
            "README.md": ROOT / "docs/plugins.md",
            "scripts/skills-mcp.py": ROOT / "scripts/skills-mcp.py",
            **files,
        },
    )


def bundle_package(
    name, version, display_name, description, short_description, members
):
    files = {
        "README.md": ROOT / "docs/plugins.md",
        "scripts/skills-mcp.py": ROOT / "scripts/skills-mcp.py",
    }
    for portable, _, _ in members:
        files.update((p, src) for p, src in portable.items() if p.startswith("skills/"))
    return packages(
        name,
        version,
        description,
        {
            "displayName": display_name,
            "shortDescription": short_description,
            "developerName": "Marsolab",
            "category": "Developer Tools",
        },
        files,
    )


def build(output: Path, *, bundle_version: str = "0.0.0-local") -> None:
    skill_dirs = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    if not skill_dirs or any(d.name in {BUNDLE, "marstack"} for d in skill_dirs):
        raise ValueError(
            f"The registry must contain skills and reserve {BUNDLE} and marstack for bundles"
        )
    plugins = {directory.name: skill_package(directory) for directory in skill_dirs}
    plugins[BUNDLE] = bundle_package(
        BUNDLE,
        bundle_version,
        "Marsolab Skills",
        "All agent skills from the Marsolab Skills repository.",
        "Use the full Marsolab skill collection",
        plugins.values(),
    )
    plugins["marstack"] = bundle_package(
        "marstack",
        bundle_version,
        "Marstack",
        "Diagnose a reported regression, fix it and verify the user-facing result. Coordinate independent workers with Rally when needed.",
        "Reproduce bugs and verify fixes",
        [plugins[name] for name in MARSTACK_MEMBERS],
    )
    marketplace = {}
    entries = []
    for name, (portable, claude, codex) in plugins.items():
        write_archive(output / f"{name}-plugin.zip", portable)
        write_archive(output / f"{name}-claude.zip", claude)
        entries.append({"name": name, "source": f"./plugins/{name}"})
        for path, source in (codex | claude).items():
            marketplace[f"plugins/{name}/{path}"] = source
    marketplace[".agents/plugins/marketplace.json"] = codex_catalog(
        "marsolab", "Marsolab Skills", list(plugins)
    )
    marketplace[".claude-plugin/marketplace.json"] = json_bytes(
        {
            "name": "marsolab",
            "owner": AUTHOR,
            "plugins": entries,
        }
    )
    marketplace["README.md"] = ROOT / "docs/plugins.md"
    write_archive(output / "marsolab-marketplace.zip", marketplace)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/plugins")
    parser.add_argument("--bundle-version", default="0.0.0-local")
    args = parser.parse_args()
    build(args.output, bundle_version=args.bundle_version)

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.3.0"]
# ///
"""Serve the packaged Rally workflow over MCP stdio on the Bot's computer."""

import json
import subprocess
import sys
from enum import StrEnum
from pathlib import Path

from mcp.server import MCPServer

SKILL_DIR = Path(__file__).resolve().parent.parent
server = MCPServer("Rally")


class Reference(StrEnum):
    ROLES = "roles"
    WORKER_SELECTION = "worker-selection"
    REX = "rex-workers"
    HERDR = "herdr-workers"
    TMUX = "tmux-workers"
    ZELLIJ = "zellij-workers"


@server.tool()
def rally_workflow() -> str:
    """Read the Rally coordination workflow before staffing a task."""
    return (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")


@server.tool()
def rally_reference(name: Reference) -> str:
    """Read a packaged Rally guide by its reference name."""
    return (SKILL_DIR / "references" / f"{name.value}.md").read_text(encoding="utf-8")


@server.tool()
def rally_inventory() -> dict:
    """Discover installed agent CLIs on the connector computer. Access and models are unverified."""
    scripts = SKILL_DIR / "scripts"
    workers = subprocess.check_output(
        [sys.executable, str(scripts / "discover-harnesses.py")], timeout=10
    )
    terminal = subprocess.check_output(
        [sys.executable, str(scripts / "detect-terminal.py"), "--shared-host"],
        timeout=10,
    )
    return {
        "scope": "computer running the Rally connector",
        "installed_harnesses": json.loads(workers),
        "terminal_context": json.loads(terminal),
    }


if __name__ == "__main__":
    server.run(transport="stdio")

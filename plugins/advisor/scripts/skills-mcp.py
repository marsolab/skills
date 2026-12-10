#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.3.0"]
# ///
"""Read skills from the plugin installed on a command connector's computer."""

from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

SKILLS = Path(__file__).resolve().parents[1] / "skills"
server = MCPServer("Marsolab Skills")


@server.tool()
def list_skills() -> list[str]:
    """List the skills included in this installation."""
    return sorted(
        p.parent.name
        for p in SKILLS.glob("*/SKILL.md")
        if not p.parent.is_symlink() and p.is_file() and not p.is_symlink()
    )


@server.tool()
def read_skill(name: str, resource: str = "SKILL.md") -> str:
    """Read a skill's instructions or a linked text resource such as references/style.md."""
    if name not in list_skills():
        raise ToolError("Choose a skill returned by list_skills")
    directory = (SKILLS / name).resolve()
    relative = Path(resource)
    target = (directory / relative).resolve()
    if (
        relative.is_absolute()
        or not target.is_relative_to(directory)
        or not target.is_file()
    ):
        raise ToolError("Choose a file inside the requested skill")
    try:
        return target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ToolError("Select a UTF-8 text resource") from exc


if __name__ == "__main__":
    server.run(transport="stdio")

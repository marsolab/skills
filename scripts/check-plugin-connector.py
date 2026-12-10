#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.3.0"]
# ///
"""Check a single-skill and a collection ZIP through the command connector."""

import argparse
import asyncio
import tempfile
from pathlib import Path
from zipfile import ZipFile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def verify(
    archive: Path, expected: set[str], guide_skill: str = "golang"
) -> None:
    with tempfile.TemporaryDirectory() as directory, ZipFile(archive) as package:
        package.extractall(directory)
        root = Path(directory)
        params = StdioServerParameters(
            command="uv", args=["run", "--script", str(root / "scripts/skills-mcp.py")]
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as client,
        ):
            await client.initialize()
            tools = await client.list_tools()
            assert {tool.name for tool in tools.tools} == {"list_skills", "read_skill"}
            listing = await client.call_tool("list_skills", {})
            assert not listing.is_error
            assert {item.text for item in listing.content} == expected
            for skill in expected:
                result = await client.call_tool("read_skill", {"name": skill})
                assert not result.is_error
                assert (
                    result.content[0].text
                    == (root / "skills" / skill / "SKILL.md").read_text()
                )
            skill_dir = root / "skills" / guide_skill
            guide = next((skill_dir / "references").rglob("*.md"))
            result = await client.call_tool(
                "read_skill",
                {
                    "name": guide_skill,
                    "resource": guide.relative_to(skill_dir).as_posix(),
                },
            )
            assert not result.is_error and result.content[0].text == guide.read_text()
            missing = await client.call_tool("read_skill", {"name": "missing"})
            assert missing.is_error
        print(
            f"{archive.name}: listed and read {len(expected)} skills and a bundled reference"
        )


async def main(output: Path) -> None:
    skills = Path(__file__).resolve().parents[1] / "skills"
    await verify(output / "golang-plugin.zip", {"golang"})
    await verify(
        output / "marstack-plugin.zip",
        {"marstack-run", "marstack-verify", "rally"},
        "marstack-run",
    )
    await verify(
        output / "marsolab-skills-plugin.zip",
        {p.parent.name for p in skills.glob("*/SKILL.md")},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    asyncio.run(asyncio.wait_for(main(parser.parse_args().archives), timeout=90))

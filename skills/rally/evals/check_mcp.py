#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.3.0"]
# ///
"""Check the supported tooling through the same stdio launcher a host uses."""

import argparse
import asyncio
import json
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(launcher: Path) -> None:
    params = StdioServerParameters(
        command="uv", args=["run", "--script", str(launcher)]
    )
    async with (
        stdio_client(params) as (reader, writer),
        ClientSession(reader, writer) as client,
    ):
        await client.initialize()
        advertised = await client.list_tools()
        assert {tool.name for tool in advertised.tools} == {
            "rally_workflow",
            "rally_reference",
            "rally_inventory",
        }
        workflow = await client.call_tool("rally_workflow", {})
        assert not workflow.is_error and "# Rally" in workflow.content[0].text
        guide = await client.call_tool("rally_reference", {"name": "tmux-workers"})
        assert not guide.is_error and "# tmux workers" in guide.content[0].text
        inventory = await client.call_tool("rally_inventory", {})
        assert not inventory.is_error
        payload = json.loads(inventory.content[0].text)
        assert payload["terminal_context"]["status"] == "shared-host"
        assert isinstance(payload["installed_harnesses"], list)
        unknown = await client.call_tool("rally_reference", {"name": "unlisted"})
        assert unknown.is_error
    print(
        "Rally stdio passed tool discovery, workflow, reference, inventory and invalid input."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "launcher",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "scripts/rally-mcp.py",
    )
    asyncio.run(
        asyncio.wait_for(check(parser.parse_args().launcher.resolve()), timeout=60)
    )

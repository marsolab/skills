#!/usr/bin/env python3
"""Find agent CLI candidates without running them or reading account settings."""

import argparse
import json
import os
import shutil

COMMON_COMMANDS = (
    "agent",
    "aider",
    "amp",
    "claude",
    "codex",
    "copilot",
    "cursor-agent",
    "droid",
    "gemini",
    "goose",
    "grok",
    "hermes",
    "kimi",
    "kiro-cli",
    "opencode",
    "pi",
    "qwen",
    "vibe",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "commands",
        nargs="*",
        help="Additional known CLI names or paths to check.",
    )
    args = parser.parse_args()

    candidates: dict[str, dict[str, str]] = {}
    working_directory = os.getcwd()
    for command in (*COMMON_COMMANDS, *args.commands):
        found = shutil.which(os.path.expanduser(command))
        if found:
            path = os.path.join(working_directory, found)
            candidates.setdefault(os.path.realpath(path), {})[command] = path

    print(
        json.dumps(
            [
                {"executable": executable, "commands": commands}
                for executable, commands in candidates.items()
            ],
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

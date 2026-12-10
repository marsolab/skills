#!/usr/bin/env python3
"""Identify the invoking terminal from local evidence without contacting a server."""

import argparse
import json
import os
import subprocess
from pathlib import Path


def terminal_markers(env):
    """Only pane/session markers count. Installed CLIs may coexist anywhere."""
    markers = {
        "rex": ("REX_SESSION", "REX_BLOCK"),
        "herdr": ("HERDR_PANE_ID", "HERDR_WORKSPACE_ID"),
        "herdr-desktop": ("HC_TERMINAL_ID",),
        "tmux": ("TMUX", "TMUX_PANE"),
        "zellij": ("ZELLIJ_SESSION_ID", "ZELLIJ_SESSION_NAME", "ZELLIJ_PANE_ID"),
    }
    found = {
        backend: [key for key in keys if env.get(key)]
        for backend, keys in markers.items()
    }
    if env.get("HERDR_ENV") == "1":
        found["herdr"].append("HERDR_ENV")
    if env.get("ZELLIJ") == "0":  # Zellij sets this to 0 inside its sessions.
        found["zellij"].append("ZELLIJ")
    return {backend: keys for backend, keys in found.items() if keys}


def ancestor_terminal():
    """The innermost local server can disambiguate inherited outer markers."""
    server_names = {
        "tmux: server": "tmux",
        "tmux": "tmux",
        "zellij": "zellij",
        "herdr": "herdr",
        "herdr-core": "herdr-desktop",
        "hc": "herdr-desktop",
        "Rex Server": "rex",
        "rex": "rex",
    }
    pid = os.getppid()
    visited = set()
    while pid > 1 and pid not in visited:
        visited.add(pid)
        try:
            row = subprocess.run(
                ["ps", "-p", str(pid), "-o", "ppid=", "-o", "comm="],
                capture_output=True,
                text=True,
                timeout=1,
                check=True,
            ).stdout.split(maxsplit=1)
            if len(row) != 2:
                return None
            pid = int(row[0])
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
        name = Path(row[1].strip()).name
        if name in server_names:
            return server_names[name]
    return None


def detect(env, shared_host=False):
    markers = terminal_markers(env)
    result = {"status": "unidentified", "terminal": None, "markers": markers}
    if shared_host:
        result["status"] = "shared-host"
    elif len(markers) == 1:
        result.update(status="candidate", terminal=next(iter(markers)))
    elif markers:
        inner = ancestor_terminal()
        if inner in markers:
            result.update(
                status="candidate", terminal=inner, evidence="process ancestry"
            )
        else:
            result["status"] = "ambiguous"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--shared-host",
        action="store_true",
        help="The host says its shell environment can belong to another pane.",
    )
    args = parser.parse_args()
    print(json.dumps(detect(os.environ, args.shared_host)))


if __name__ == "__main__":
    main()

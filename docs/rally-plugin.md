# Rally

Rally helps an agent choose specialists, assign work and verify the result.
A local agent can open and supervise workers in the invoking Rex, Herdr, tmux
or Zellij session. A hosted chat can plan and use the delegation tools available
to it. A terminal on a Bot's cloud computer operates on that computer.

Try **“Use Rally to review this change. Choose an implementation worker and
an independent reviewer, and show me the checks that passed.”** To check setup
without starting a worker, ask **“Use Rally to inventory my available agents.”**

## Install

Pick one package for each client. The version appears at the end of the filename.

| Client | Package | Install and verify |
| --- | --- | --- |
| ChatGPT Chat or Work | `rally-plugin-VERSION.zip` | In Plugins, choose **Upload plugin** when available. Select the ZIP itself, install Rally, then mention **@Rally** in a new chat. Upload availability depends on your plan and workspace permissions. [ChatGPT plugins](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) |
| Claude Cowork | `rally-claude-VERSION.zip` | Open **Customize → Plugins**, choose the personal plugin upload option, and select the ZIP. Open Rally to see its skill. [Claude plugins](https://support.claude.com/en/articles/13837440-use-plugins-in-claude) |
| Claude Code | `rally-claude-VERSION.zip` | Run `claude --plugin-dir /absolute/path/to/rally-claude-VERSION.zip plugin details rally` to check its contents. Start Claude with the same `--plugin-dir` and invoke `/rally:rally`. [Claude Code authoring](https://code.claude.com/docs/en/plugins/create) |
| Cursor or Grok Build Agents Window | `rally-plugin-VERSION.zip` | Extract into `~/.cursor/plugins/local/rally/` so `plugin.json` is directly in that folder. Reload the window and look for Rally in **Customize**. Local imports must be enabled. [Cursor local plugins](https://cursor.com/docs/plugins#test-plugins-locally) · [Grok Build plugins](https://docs.grok.com/build/agents-window/plugins) |
| VS Code with GitHub Copilot | `rally-plugin-VERSION.zip` | Extract to a directory. In **Agent Customizations → Plugins**, select **Install a plugin from source** and choose the extracted folder. Check Rally under the same agent harness. [VS Code agent plugins](https://code.visualstudio.com/docs/agent-customization/agent-plugins) |
| Codex CLI | `rally-codex-marketplace-VERSION.zip` | Extract the archive into a permanent folder, run `codex plugin marketplace add /absolute/path/to/that-folder`, then `codex plugin add rally@rally-local`. Start a new session and select the Rally skill. [OpenAI local marketplaces](https://developers.openai.com/plugins/build/plugins) |

### Grok Bot

Grok Bot can use Rally privately through a **Command** connector. Upload
`rally-plugin-VERSION.zip` to the Bot's computer, extract it to a persistent
folder, and confirm `uv --version` there. The launcher uses Python 3.11+ and
resolves its SDK dependency on first run.

In the desktop app, open **Connect apps → Add a custom connector**. Name it
**Rally**, choose **Command**, and use these values on the Bot's computer.

- **Command** — the absolute path printed by `command -v uv`.
- **Arguments** — `run`, `--script`, and the absolute path to
  `skills/rally/scripts/rally-mcp.py` in the extracted package, each as its own
  argument.

Select **Add plugin**. Ask the Bot to use Rally to read its workflow and list
the agent CLIs available on its computer. The connector provides instructions,
terminal guides and read-only inventory. Starting workers requires the Bot's
own shell tools and a verified target. Grok Bot provides a separate marketplace
submission flow for public plugins. [Grok Bot connectors](https://docs.grok.com/grok-bot/computer-and-apps)
· [xAI plugin submission](https://grok.com/marketplace/submit-a-plugin)

### Local connector tools

Claude and the Codex CLI package register the same local connector. Install
`uv` on the computer running the host to enable its three tools. First use
resolves the Python SDK. `rally_workflow` loads the coordination instructions,
`rally_reference` loads a guide by name, and `rally_inventory` lists installed
agent CLIs. A shared connector process cannot identify an individual chat's
pane. Rally verifies that target through the host's shell when dispatching.

## Build from source

From the Marsolab Skills repository, run:

```sh
uv run scripts/package-rally.py
```

The archives appear in `dist/rally/`. Each contains the same Rally workflow,
references and runtime helpers from `skills/rally/`. The portable archive
uses Agent Plugins 1.0. Claude uses its native manifest. The Codex archive
adds local connector registration and a marketplace. [Agent Plugins specification](https://agent-plugins.org/specification)

For a new release, bump `metadata.version` in `skills/rally/SKILL.md`
when changing the workflow, plugin packaging, or bundled instructions. The
release workflow attaches all three plugin archives to that Rally version.

# Install Marsolab Skills

Install `marsolab-skills` for the complete collection, `marstack` for the
engineering workflow, or choose an individual plugin. Each individual plugin contains its skill, references and runtime
helpers. The collection contains those same skills under one plugin name. Choose
one installation mode per skill to avoid duplicate commands.

## Claude Code and Codex

The `plugins` branch of [marsolab/skills](https://github.com/marsolab/skills)
is the installable marketplace. Register it once in your client.

```sh
claude plugin marketplace add 'marsolab/skills#plugins'
```

```sh
codex plugin marketplace add marsolab/skills --ref plugins
```

| Install | Claude Code | Codex CLI |
| --- | --- | --- |
| All skills | `claude plugin install marsolab-skills@marsolab` | `codex plugin add marsolab-skills@marsolab` |
| Marstack | `claude plugin install marstack@marsolab` | `codex plugin add marstack@marsolab` |
| Go only | `claude plugin install golang@marsolab` | `codex plugin add golang@marsolab` |

Use any skill directory name in place of `golang`. Open a new session after
installing. For example, in Claude Code use `/marsolab-skills:golang` for the
collection or `/golang:golang` for the individual plugin. In Codex select the
installed skill from the skills menu. [Claude marketplaces](https://code.claude.com/docs/en/plugins/install)
· [Codex marketplaces](https://developers.openai.com/plugins/build/plugins)

In Claude Code, start Marstack with `/marstack:marstack-run`. In Codex use
`$marstack-run`. For a verification-only request choose `marstack-verify`.
Rally is included for assignments that need independent workers.

## ChatGPT, Claude Cowork, Cursor and VS Code

Choose a ZIP from the [plugin downloads](https://github.com/marsolab/skills/tree/plugins/archives).
Use `marsolab-skills` for the full collection, `marstack` for the engineering
workflow, or a skill name such as `sqlite`
for a single plugin.

| Client | Package | Installation |
| --- | --- | --- |
| ChatGPT | `<name>-plugin.zip` | In Plugins choose **Upload plugin** if your workspace permits uploads. Select the ZIP and mention the installed plugin in a new chat. [ChatGPT plugins](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) |
| Claude Cowork | `<name>-claude.zip` | In **Customize → Plugins**, upload the ZIP as a personal plugin. [Claude plugins](https://support.claude.com/en/articles/13837440-use-plugins-in-claude) |
| Cursor and Grok Build Agents Window | `<name>-plugin.zip` | Extract into `~/.cursor/plugins/local/<name>/` with `plugin.json` directly inside that directory. Reload the window and check **Customize**. [Local plugins](https://docs.grok.com/build/agents-window/plugins) |
| VS Code with GitHub Copilot | `<name>-plugin.zip` | Extract to a folder and select it under **Agent Customizations → Plugins → Install a plugin from source**. [VS Code plugins](https://code.visualstudio.com/docs/agent-customization/agent-plugins) |

## Grok Bot

Extract the chosen portable ZIP on the Bot's computer. In **Connect apps →
Add a custom connector**, select **Command**. Set the command to the absolute
path to `uv` and enter three separate arguments: `run`, `--script` and the
absolute path to `scripts/skills-mcp.py` in the extracted directory. Select
**Add plugin**, then ask the Bot to list the installed skills or read a skill
by name. The connector reads the bundled instructions and references. Tools
called for by a skill, such as Things on macOS, must be available on the
computer doing the work. [Grok Bot connectors](https://docs.grok.com/grok-bot/computer-and-apps)

Claude and Codex also register Rally's terminal inventory connector when the
selection includes Rally. That connector requires `uv` on the host.
[Rally connector details](https://github.com/marsolab/skills/blob/main/docs/rally-plugin.md)

## Build and install locally

In a source checkout, run the following commands. Keep the extracted
marketplace at a stable path when registering it with a local client. Extract
each new local build into an empty directory.

```sh
uv run scripts/package_plugins.py
mkdir dist/plugins/marketplace && unzip -q dist/plugins/marsolab-marketplace.zip -d dist/plugins/marketplace
claude plugin marketplace add ./dist/plugins/marketplace
# Or, with Codex
codex plugin marketplace add ./dist/plugins/marketplace
```

Use the same install commands as for the Git marketplace. The individual
plugin manifests carry their skill's version. CI sets both bundle versions
to `1.0.<first-parent commit count>` from the full Git history. A local build defaults to `0.0.0-local` and
accepts `--bundle-version` for reproducing a published collection.

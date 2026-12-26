# Marsolab Skills

Install the entire collection as **Marsolab Skills**, or install just the
plugin you need. The repository also supports the standalone Agent Skills CLI.

## Install as plugins

| Client | Register the repository | Install all skills | Install Go only |
| --- | --- | --- | --- |
| Claude Code | `claude plugin marketplace add 'marsolab/skills#plugins'` | `claude plugin install marsolab-skills@marsolab` | `claude plugin install golang@marsolab` |
| Codex CLI | `codex plugin marketplace add marsolab/skills --ref plugins` | `codex plugin add marsolab-skills@marsolab` | `codex plugin add golang@marsolab` |

Substitute any name from the registry for `golang`. For ChatGPT, Claude
Cowork, Cursor, Grok and VS Code, choose the collection or an individual ZIP.
[Downloads](https://github.com/marsolab/skills/tree/plugins/archives)
· [Installation instructions and local builds](docs/plugins.md)

## Install as standalone skills

Install every skill into all three agents with the open source Skills CLI:

```shell
npx skills add marsolab/skills \
  --skill '*' \
  -a codex -a claude-code -a cursor \
  --copy -y
```

To inspect the registry or install one skill:

```shell
npx skills add marsolab/skills --list
npx skills add marsolab/skills --skill golang -a codex
```

For a manual project installation, copy or symlink a complete skill directory
to the relevant location:

| Agent | Project skill directory |
| --- | --- |
| Codex | `.agents/skills/<name>/` |
| Claude Code | `.claude/skills/<name>/` |
| Cursor | `.agents/skills/<name>/` or `.cursor/skills/<name>/` |

Keep the whole directory together so references, scripts, assets, evaluations,
and optional agent metadata remain available.

## Registry

| Skill | Focus |
| --- | --- |
| [advisor](skills/advisor/SKILL.md) | Advice from stronger models |
| [golang](skills/golang/SKILL.md) | Go development, testing, and tooling |
| [mactidy](skills/mactidy/SKILL.md) | Safe macOS agent-development cleanup |
| [mars](skills/mars/SKILL.md) | Apply user-defined principles to a task |
| [principle-goal-driven-execution][goal] | Define and verify success |
| [principle-keep-it-simple][simple] | Choose the simplest solution |
| [principle-plan-before-act][plan] | Agree on a plan before implementation |
| [principle-surgical-changes][scope] | Keep edits within scope |
| [prlist](skills/prlist/SKILL.md) | List your open GitHub PRs or GitLab MRs across the current host |
| [rally](skills/rally/SKILL.md) | Coordinate workers in the current Rex, Herdr, tmux, or Zellij session |
| [refine](skills/refine/SKILL.md) | Rewrite prompts and clarify missing decisions through native agent forms |
| [sqlite](skills/sqlite/SKILL.md) | Production SQLite engineering |
| [things](skills/things/SKILL.md) | Capture tasks in Things 3 |

[goal]: skills/principle-goal-driven-execution/SKILL.md
[simple]: skills/principle-keep-it-simple/SKILL.md
[plan]: skills/principle-plan-before-act/SKILL.md
[scope]: skills/principle-surgical-changes/SKILL.md

The `mars` plugin includes all four principles. Each principle also works
on its own. Install the full Mars workflow with the standalone CLI:

```shell
npx skills add marsolab/skills --skill mars principle-plan-before-act \
  principle-keep-it-simple principle-surgical-changes \
  principle-goal-driven-execution
```

The `golang` skill contains the complete Go workflow in one portable directory.
Its entrypoint routes to topic folders under `references/`: development, style,
errors, concurrency, logging, testing, HTTP, CLI, SQL, and lint. Executable
helpers live under `scripts/lint/` and `scripts/testing/`, with the bundled
golangci-lint configuration under `assets/lint/`.

If an installation still contains the former individual Go skills, remove
those installed copies when switching to `golang` to avoid duplicate guidance.

The `advisor` skill lets any model consult a more capable subagent and receive
its advice in the requester's existing context. The advisor returns analysis;
the original model retains execution and validation. It requires native
subagents with explicit model selection and does not change the chat model.
Consultations can solve a blocker, give an independent answer, or critique a
specific proposal.

## Registry Contract

Each registry entry has this shape:

```text
skills/<name>/
├── SKILL.md
├── agents/       # optional agent-specific presentation metadata
├── assets/       # optional
├── evals/        # optional
├── references/   # optional
└── scripts/      # optional
```

`SKILL.md` uses portable Agent Skills frontmatter. `name` and `description` are
required. A quoted semantic version lives under the string-valued `metadata`
map so the top-level schema stays portable:

```yaml
---
name: my-skill
description: Explain what the skill does and when an agent should use it.
metadata:
  version: "1.0.0"
---
```

The directory name must exactly match `name`. Use lowercase kebab-case, keep
relative links inside the skill directory, and avoid host-specific invocation
syntax in the skill instructions. Files such as `agents/openai.yaml` are
optional enhancements, not registry entries or wrappers.

## Contributing

Add or change the canonical files directly under `skills/`, then validate them:

```shell
uv run scripts/validate-skills.py
uvx ruff check scripts/
uvx ruff format --check scripts/
RUSTFLAGS="-Dwarnings" cargo clippy \
  --manifest-path skills/mactidy/scripts/mactidy-cli/Cargo.toml \
  --all-targets --all-features --locked
```

The release workflow validates every pull request. On `main`, a changed skill
can be packaged as a standalone archive and released under the tag
`<skill>-v<version>`; releases do not define the registry.

To recover missed releases, run **Validate and Release Skills** manually on
`main` with `skill_folder` set to `all` (the default) or a single skill name.
Existing version tags are skipped. Bump `metadata.version` before releasing a
skill whose packaged files have changed since its last release. Archives contain
only the committed files in that skill directory.

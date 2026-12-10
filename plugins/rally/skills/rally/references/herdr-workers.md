# Herdr workers

Herdr TUI uses `herdr`. The desktop app uses `herdr-app` for placement and
`hc` for the terminals that run the programs. Keep the inherited socket and
machine context throughout. Different servers can assign identical IDs.

## Herdr TUI

Check the installed `herdr --skill`. In a managed pane, expect `HERDR_ENV=1`
and `HERDR_PANE_ID`. Use the executable at `HERDR_BIN_PATH` when supplied and
preserve `HERDR_SOCKET_PATH`. Resolve the caller and capture the baseline.

```sh
herdr pane current --current
herdr pane list --workspace "$workspace_id"
```

Take the live pane, workspace and tab from the caller response. Moving a pane can
change its workspace-qualified ID while its original shell retains the old
environment. Use the resolved ID for subsequent operations.

Split beside the caller or a related worker. Keep the user's focus. Read the
new ID from `.result.pane.pane_id`. Use a unique agent name, a supported
`--kind`, and verified provider arguments.

```sh
herdr pane split --pane "$anchor" --direction right --cwd "$worker_dir" --no-focus
herdr agent start "$worker_name" --kind "$kind" --pane "$worker_pane" -- ARGUMENTS
herdr agent prompt "$worker_name" "$brief" --wait --timeout 30000
herdr agent read "$worker_name" --source recent-unwrapped --lines 80
```

If the selected CLI has no native agent kind, use `herdr pane run` in the new
idle shell with a safely quoted worker launcher and `herdr pane read` on the
returned pane. After a timeout, inspect the existing pane and agent state
before retrying. Save output and exit evidence. Once the agent and descendants
have exited, run `herdr pane close "$worker_pane"` and verify the ID disappeared
from the workspace list. [Herdr agent automation](https://herdr.dev/tui/docs/agent-automation/)

## Herdr desktop and core

Use `hc --skill` and `herdr-app --skill`. Resolve the caller with
`hc get --json "$HC_TERMINAL_ID"`. Verify the live caller's `.address`.
Match its terminal address to its pane and space in `herdr-app ls` when
the app is running. Use that placement for visible workers automatically.
Keep the machine qualifier when present. Pane and terminal IDs address
different objects.

Give `tab.new` the resolved space, a name, the worker
folder, argv as a JSON array, and an initial task if supported by the CLI.
Group related workers with a split targeted at the returned pane. Check the
installed arguments with `herdr-app commands`.

```sh
herdr-app do tab.new --space "$space" --name "$label" --folder "$worker_dir" --argv "$argv_json" --task "$brief"
herdr-app do pane.split --pane "$anchor_pane" --direction right --argv "$next_argv_json"
```

For a core-only caller or a background assignment, launch a child on the same
core with the verified CLI, model and brief. Record its returned terminal
address and use it throughout. Include `--no-daemon` for Codex versions with a
shared background server, including Codex launched through a core template.

```sh
hc run --bg --json --parent "$HC_TERMINAL_ID" --cwd "$worker_dir" -- COMMAND ARGUMENTS
hc get --json "$worker_terminal"
hc read --lines 80 "$worker_terminal"
hc wait "$worker_terminal" --timeout 30
```

Check agent readiness and first-message delivery before resending a brief.
An idle interactive agent may need another turn or a provider-specific exit.
Once its result is saved and its descendants have exited, remove the finished
terminal with `hc rm "$worker_terminal"`. Confirm absence with `hc ls --all`
and, for visible workers, inspect the app layout. Close only owned panes still
present. Preserve shared spaces, tabs, and the caller.

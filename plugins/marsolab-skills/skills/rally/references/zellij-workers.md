# Zellij workers

Use the inherited session and `ZELLIJ_PANE_ID` to locate the caller. On
versions that supply `ZELLIJ_SESSION_ID`, run `zellij action` with the same
environment throughout. Its stable ID survives a rename. On earlier versions,
use `zellij --session "$ZELLIJ_SESSION_NAME" action` after checking the live
session and caller. A known rename or recycled name requires fresh identity
evidence before dispatch.

```sh
zellij action list-panes --json
```

Match a live row with numeric `id` equal to `ZELLIJ_PANE_ID` and
`is_plugin: false`. Record its `tab_id` and the baseline. Zero is valid for
either ID. CLI pane addresses use `terminal_N`; plugins have a separate ID
space. Always target the verified tab or pane.

In an attached session, open a background task tab for the first worker. Record
the returned numeric tab ID and find its initial terminal pane in the live list.
A detached session can return a tab ID before any tab is observable. Reconcile
the live list before adding work or retrying a launch. For a sibling in an
existing tab, use that verified tab's ID directly. Save each returned pane ID.

```sh
zellij action new-tab --no-focus --cwd "$worker_dir" --name "$workstream" -- COMMAND ARGUMENTS
zellij action list-panes --json
zellij action new-pane --tab-id "$tab_id" --no-focus --cwd "$worker_dir" --name "$worker_name" -- COMMAND ARGUMENTS
zellij action list-panes --json
zellij action dump-screen --pane-id "$worker_pane" --full
```

Verify the returned ID, expected tab, process or output before reporting
launch. Keep the pane open on exit until results are captured. Check
`exited`, `exit_status`, and any assignment artifacts. When the worker and its
descendants have exited, run `zellij action close-pane --pane-id "$worker_pane"`
and re-list panes. Preserve the original session and user panes. If a command
times out, reconcile the current list against the baseline before retrying.

Check `zellij action new-pane --help` and the installed version's introspection
and targeting capabilities. If that version cannot identify or explicitly
address the intended pane, report the limitation. [Zellij integration](https://zellij.dev/documentation/integration.html)
and [programmatic control](https://zellij.dev/documentation/programmatic-control.html).

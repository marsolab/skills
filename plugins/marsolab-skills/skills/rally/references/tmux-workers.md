# tmux workers

Keep the invoking socket, session, and pane together. Parse `TMUX` from the
right into the socket path, server PID and numeric session index. The socket
path can contain commas. The stable session ID is a literal dollar sign
followed by that index. `TMUX_PANE` is the caller's percent-prefixed pane ID.

```sh
session_index=${TMUX##*,}
socket_and_pid=${TMUX%,*}
server_pid=${socket_and_pid##*,}
socket=${socket_and_pid%,*}
session_id=\$${session_index}
tmux -S "$socket" list-panes -s -t "$session_id" -F '#{pid} #{session_id} #{window_id} #{pane_id} #{pane_dead}'
```

Match the server PID, session, and live caller pane in the same row. Save the
baseline. A linked window can appear in more than one session. Keep this
socket and explicitly target the resolved session even when clients switch
focus.

Start the first worker in a detached task window. Save the returned window
and pane IDs. Split a live owned worker for the next related assignment.

```sh
fmt='#{session_id} #{window_id} #{pane_id}'
tmux -S "$socket" new-window -d -t "$session_id:" -P -F "$fmt" -c "$worker_dir" -n "$workstream" COMMAND ARGUMENTS
tmux -S "$socket" split-window -d -t "$anchor_pane" -P -F "$fmt" -c "$worker_dir" COMMAND ARGUMENTS
tmux -S "$socket" capture-pane -p -S - -t "$worker_pane"
```

Pass argv separately. For short-lived workers, use a launcher that records
output and exit status in the assignment directory before it returns. tmux
can remove a pane immediately on exit. For a retained pane, inspect
`#{pane_dead}` and `#{pane_dead_status}`. A disappeared pane alone cannot
prove success. After collecting results and confirming descendant shutdown,
use `tmux -S "$socket" kill-pane -t "$worker_pane"` for an owned pane that
still exists. Re-list the session and reconcile owned IDs with the baseline.
tmux removes the window when its last pane closes. [tmux manual](https://man.openbsd.org/tmux.1)

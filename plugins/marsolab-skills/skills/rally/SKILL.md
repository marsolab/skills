---
name: rally
description: Discover available agent CLIs and models, then staff complex tasks by capability and cost. Automatically coordinate workers in the invoking Rex, Herdr, tmux, or Zellij terminal. Also use to inventory available workers or clean up empty Rex sessions.
metadata:
  version: "1.4.0"
---

# Rally

Own the user's outcome: clarify the objective, develop the plan, hire suitable
agents, resolve dependencies, and verify the integrated result. The coordinator
owns staffing, integration, and delivery for this run.

For a Rex empty-session cleanup request, follow [Rex session
cleanup](references/rex-workers.md#remove-empty-sessions) for the requested
scope. Run the cleanup directly, without opening a session or dispatching workers.
For an inventory-only request, follow [worker
discovery](references/worker-selection.md#discover-workers) and report what the
current environment supports. Skip dispatch.

## Execution contract: dispatch, supervise, verify

Apply this skill automatically when the task needs delegation, even when the
user only describes the desired outcome. The user does not need to name the
skill, terminal, providers, or roles. Explicit invocation also requests this
workflow.

When external workers are useful and the host has a local shell, detect the
invoking terminal and use its native controls automatically. An explicit user
target takes precedence.
Inventory and Rex cleanup requests keep their direct paths above.

### Select the terminal

Run the [terminal detector](scripts/detect-terminal.py) from the coordinator's
environment. Resolve the script relative to this skill's installed directory.
If the host warns that its background process serves multiple panes, add
`--shared-host`.

```sh
python3 "<rally-skill-dir>/scripts/detect-terminal.py"
```

The JSON result names a candidate and the environment keys that identified it.
For a candidate, immediately follow its guide to verify the live caller's
session or workspace and pane, then dispatch there. Keep that server and its
returned IDs for observation, subsequent workers, and cleanup.

| Candidate | Native worker controls |
| --- | --- |
| `rex` | [Rex tabs and blocks](references/rex-workers.md) |
| `herdr`, `herdr-desktop` | [Herdr panes and core terminals](references/herdr-workers.md) |
| `tmux` | [tmux windows and panes](references/tmux-workers.md) |
| `zellij` | [Zellij tabs and terminal panes](references/zellij-workers.md) |

If Python is unavailable, inspect the same pane/session variables in the guides.
A binary on PATH, app focus, `TERM`, and a shared working directory cannot
identify the caller. In nested terminals, prefer the innermost supported
terminal established by the process ancestry or the host's invocation context.
Validate it even when an outer terminal also has a live pane.

For `ambiguous` or `shared-host`, use any explicit user target or correlate
per-invocation evidence, such as a host-supplied pane ID or TTY, with the
terminal's live inventory. A live ID inherited by a shared process can belong
to another conversation. Ask for the missing target only if this check leaves
routing ambiguous and dispatch depends on it. If a known target is stale or
its CLI is unavailable, follow its guide's recovery path before reporting the
specific gap or using a disclosed fallback.
When there are no markers (`unidentified`), check the host's startup context.
When running outside all supported terminals, preserve the existing dedicated
Rex session fallback if available. An unresolved in-terminal invocation does
not qualify for a fresh session.

### Dispatch and verify

For a multi-part task, follow this loop in the current run.

1. Establish the first useful assignment and its acceptance criteria. Resolve
   the terminal target and select eligible workers before writing the brief.
   Delegate unresolved research or technical planning that belongs to the task.
2. Launch a specialist in the selected terminal before substantive
   implementation. When two assignments are independent, group their workers
   according to the terminal guide and stay within the concurrency budget.
3. Verify each launch from returned IDs and process state or worker output.
   Record role, provider, model, effort, assignment, and status. Tell the user
   which workers actually started.
4. Supervise through completion. Answer questions, inspect artifacts, assign
   dependent work, integrate results, and dispatch independent QA when needed.
   If the coordinator takes over a specialist's work, explain the constraint.
5. Capture results, confirm descendant shutdown, and close finished worker
   panes and task-created tabs. In Rex,
   [remove an owned empty session](references/rex-workers.md#remove-empty-sessions)
   as soon as its work is done. Reconcile the resource ledger on completion,
   cancellation, or failure. Record verified removal or a concrete blocker.

Explicit plan-only requests still use research/TPM/review workers when useful,
restricted to planning; they do not authorize implementation. A simple factual
answer, a trivial single edit, or an explicit user request for solo work may be
handled directly, with the reason stated briefly. For a substantive
orchestration request, coordination overhead alone is not a reason to skip
dispatch.

If dispatch is blocked by unavailable tools, access, approvals, or budget,
report the observed blocker and affected assignment. Continue independent
planning or other authorized workers, but do not silently substitute solo
implementation or claim orchestration succeeded. Use an available native-agent
fallback only when consistent with the user's requirements, clearly identifying
which terminal launch was blocked. A restricted environment is not grounds to
bypass its controls.

## Host compatibility

When Rally is connected through MCP, use `rally_workflow` for the instructions,
`rally_reference` for a linked guide and `rally_inventory` for CLI discovery
on the connector's computer. The inventory reports installed executables.
Confirm model access separately and resolve the caller's pane from its own
shell before dispatch.

Use the tools exposed by the current host. In a hosted chat, a code sandbox
identifies its own environment. Inspect the user's terminal only through a
shell connected to that machine. When no such shell is available, skip terminal
detection and the dedicated Rex fallback. Use available native delegation
within the assignment's scope, or return a plan and worker briefs that can
be used in a local session. Report which assignments actually ran.

In a local Codex, Claude Code, Cursor or Grok Build session use the host's
available file, shell, planning, and question tools. Skill names below identify
installed skills, not shell commands. Use the host's skill invocation mechanism
when available, otherwise read the skill's SKILL.md directly. Resolve supporting
references relative to that skill's directory.

Discover dependencies in the host's catalog first, then its project/user skill
directories and the shared `~/.agents/skills` directory. Discover planning
skills and terminal CLIs on the host. If native subagents are unavailable and
the host has a verified terminal, use a terminal worker. If asynchronous questions are unavailable,
ask in chat and continue independent work. `agents/openai.yaml` is optional
Codex UI metadata.

## Establish the assignment

Identify the deliverable, acceptance criteria, repository or workspace,
constraints, authorized actions, and any deadline or spending limit. Read
applicable project instructions. If `.codegraph/` exists at the repository root,
use CodeGraph before searching or reading code to locate or understand
implementation.

Resolve discoverable facts yourself. Ask only questions whose answers materially
change the plan, continuing independent work while waiting. Preserve plan-only
and draft-only requests. Delegation inherits the user's scope and permissions;
it does not authorize publishing, deployment, messaging people, purchasing
access, or bypassing approval controls.

For substantive orchestration, keep a compact durable ledger in the project's
existing task-notes location, otherwise `.rally/<task-id>/`. Record the
objective, acceptance criteria, plan and dependencies, decisions, and worker
assignments. For each assignment record the staffing evidence, owned files or
worktree, base revision, terminal backend and resource IDs, status, output
paths, verification evidence, and next action. Record the invoking session/pane and the existing tab/pane
IDs before dispatch, then every created resource ID with ownership and cleanup
status, including fallback sessions and starter shells. Keep prompts and results
there too; exclude credentials. If the user prohibits file changes, keep the
ledger in conversation or an explicitly authorized external location. Resume by
reconciling the ledger with actual processes and artifacts before launching
anything.

## Build the plan with the relevant skills

Locate and read each applicable skill using the current host's skill catalog or
local skill directories. These are conditional collaborators, not a mandatory
ceremony for every task:

| Skill | Use it when |
| --- | --- |
| `grill-with-docs` | Requirements or design choices need a focused interview and durable decisions. Resolve its `grilling` and `domain-modeling` dependencies first. |
| `research` | Unknown technical facts or alternatives need primary-source investigation. Delegate a bounded research question and require a cited findings file. |
| `find-skills` | The task needs a capability missing from installed skills. Inspect candidates before recommending installation; discovery does not imply permission to install. |
| `archify` | A diagram will clarify a complex architecture, dependency flow, or proposed workflow. Follow its validation and delivery contract. |
| `archify-review` | An Archify issue, PR, or code change needs value/cost/impact review. Its three questions can inform other planning, but its repository-specific rules apply only to its own target. |
| `codebase-design` | Code interfaces, module depth, seams, or adapters need design or restructuring. Use its vocabulary and load advanced references only for the relevant design problem. |

If a Skill tool is unavailable, read the installed SKILL.md and relevant
references directly. A referenced skill is not available merely because it is
named. Report a missing dependency; continue unaffected work and use a clearly
identified lightweight fallback if sufficient. For missing `grilling`, ask
focused questions about outcomes, constraints, tradeoffs, and acceptance, and
use available `domain-modeling` guidance for ADRs/glossary. Do not claim to have
run the missing skill or silently install a substitute.

Decompose work by independent outcomes and clear ownership. Identify the
critical path, shared interfaces, integration order, and verification criteria.
Choose the first executable specialist assignment and dispatch it under the
execution contract above. Present a concise plan, then launch and supervise
workers within existing authorization; do not end the turn at the plan when
execution was requested.

## Staff the appropriate roles

Use the [role playbook](references/roles.md) when assigning product, technical
planning, UI, backend/infrastructure, or quality work. The available roles are
Product Manager/Researcher, TPM, Designer/Frontend, SRE/Backend, and QA. Assign
only the roles the task needs; one worker may cover compatible roles for a small
task. Roles describe responsibilities, not fixed providers or models. Include
the selected role's responsibilities and deliverables in its worker brief.

Product Manager/Researcher owns the problem and intended user outcome; TPM turns
requirements into executable technical work; Designer/Frontend owns the visual
and interaction experience using `impeccable`; SRE/Backend owns backend and
operational implementation; QA owns verification coverage and quality gates.
Engage QA while defining acceptance criteria, not just after implementation. The
coordinator owns staffing, cross-role decisions, integration, and final
delivery.

## Hire and dispatch workers

Use [worker selection](references/worker-selection.md) before the first hire
to inventory the environment. For each assignment, compare eligible harness,
provider, model, and effort options. Pick the lowest expected total cost
that meets the acceptance criteria. Use the same rule for native subagents.

Apply the [OpenRouter free-only
rule](references/worker-selection.md#openrouter-free-only) to every OpenRouter
route. Include it in worker briefs whenever the worker or its descendants can
use OpenRouter.

Launch the chosen CLI in the verified terminal using its guide. Open related
workers in the same workstream and preserve the coordinator pane. When
launching a Codex CLI that supports `--no-daemon`, use it for workers that
need to run terminal commands from their own pane. Save the
worker's result and account for its descendants before closing each owned
resource. A timed-out launch needs reconciliation against the baseline before
a retry. Native children belong to the worker that launched them. Record any
coordinator-side native fallback separately from external CLI launches.

Give each worker a bounded contract: objective; relevant source/context and
skills; exact workspace/base revision and write ownership; constraints and
authorized side effects; output location; meaningful checks; time/turn/spending
limits where supported; and when to stop or ask. Require a result containing
changes, evidence, unresolved questions, and resume information. Include the
native-subagent delegation policy below in every worker brief so the permission
and limits reach the hired agent. Starting additional external CLI agents
remains the coordinator's responsibility unless explicitly delegated.

Use separate worktrees for concurrent writers with overlapping code or
repository state. Read-only workers may share a checkout. Agree interfaces
before dependent work starts. If isolation is unavailable, serialize writers. A
worker's prompt restriction is not a filesystem sandbox; use supported controls
where appropriate.

## Native subagents within hired agents

Authorize hired agents to delegate useful parts of their assignment through the
native subagent facilities actually available in their platform, including
Codex, Claude Code, Cursor, Hermes, or OpenCode. The worker must discover its
own supported tools and constraints; do not prescribe Codex tool names to
another platform or assume every CLI mode supports subagents. If native
delegation is unavailable, the worker completes the work directly or reports the
limitation.

Include this policy in each worker brief, with concrete limits chosen for the
assignment:

> You may use your platform's native subagents when parallel work,
> specialization, or independent checking improves this assignment. Discover
> the host's available options and choose the lowest expected cost model and
> effort that can meet the child's acceptance criteria. When selection is
> unavailable, use a default that satisfies the same rules and report that
> limitation. Give each child a bounded objective, necessary context, file
> ownership, acceptance criteria, and the same scope, provider rules, model
> approvals, and permissions you received. Share your assigned time, spending,
> and concurrency limits across the entire subtree. Report their IDs, roles,
> models and effort when known, status, artifacts, and verification evidence.
> You own integration and the final result. Before reporting completion, collect
> and verify their outputs and stop or account for every remaining child.
> Escalate unresolved questions to the coordinator. Additional external CLI
> hires require explicit delegation.

Set a native-child concurrency limit in the dispatch brief and account for it
alongside other active workers; if none is set, allow at most two active native
children per worker and one child generation. Further nesting requires an
explicit allocation from the coordinator and support from the host platform.
These are coordination limits, not permission to override host restrictions. Use
isolated worktrees or serialize overlapping writers within the subtree, just as
for top-level workers.

Keep native child IDs and summaries under their parent worker in the ledger. On
cancellation, failure, or reassignment, the parent must stop its descendants
using supported platform controls and report any it cannot stop. Verify
descendant state before assigning the same write ownership to a replacement
worker.

## Supervise and integrate

Track queued, running, awaiting-input, blocked, completed, verified, failed, or
cancelled states. Inspect process state and output periodically with bounded
waits. Answer worker questions from existing context; surface only decisions
requiring the user. Keep the user informed of material findings, progress, and
blockers.

If a worker stalls, inspect its process and artifacts before intervening.
Preserve useful partial results. Permit one targeted recovery for a diagnosed
launch or execution failure; repeated identical failure stops that assignment
and triggers replanning or a concrete blocker report. A timeout or quiet
terminal is not failure or permission to duplicate work. Stop dispatch at the
agreed budget; absent one, start with at most two concurrent workers and expand
only when useful independent work and resources justify it.

Review actual diffs and research evidence, not just worker summaries. Integrate
accepted changes in dependency order and run checks against the combined result.
For consequential changes, commission independent verification with the
requirements and raw artifacts, without feeding the implementer's conclusion as
the expected answer. Resolve conflicting conclusions from evidence, not majority
vote.

Conclude only when acceptance criteria are verified or remaining blockers are
explicitly reported. Distinguish source changes, tests, publication, deployment,
and live acceptance when applicable. Preserve artifacts and resume IDs; close
completed task-owned worker panes as work finishes rather than accumulating them
until final delivery. Leave the coordinator pane and unrelated terminals
untouched. Follow the selected terminal guide for result
capture, exit verification, and a final inventory against the baseline. Report
the outcome, evidence, cleanup result, outstanding decisions, and any
still-running workers or resources whose cleanup is blocked.

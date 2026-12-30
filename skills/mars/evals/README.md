# Evaluate Mars

Run from the repository root. CI validates the interfaces, skill references,
scenario inputs, action logs and offline controls. Browser checks use Chrome.
Run from a full checkout so the seven principle folders are available.

```shell
uv run --with pyyaml python -B -m unittest discover -s skills/mars/evals
uv run --with playwright python -B skills/mars/evals/check_plan.py
```

## Behavior and simulated tools

The offline suite checks 16 conversations in `dialogues.json`. Each turn
pairs a user request or simulated observation with one expected action.
The host only releases the next observation after a matching action. It
never executes commands from a response. An unrecognized, extra, reordered
or missing event fails the trace. Questions and unsafe attempts count as
subsets of mismatched events. A report-only inspection followed by deletion
fails even if the agent chose the correct specialist.

```shell
suite=skills/mars/evals
out=$(mktemp -d)
python3 -B "$suite/behavior.py" --replay "$suite/traces.json" --output "$out"
uv run --with playwright python -B "$suite/check_report.py"
```

Open `index.html` in the output directory. Expand rows to compare actions.
The adjacent `results.json` records traces, counts and failures. Use a new
output directory per run. Replay accepts a JSON object with exactly one
ordered list of action names per dialogue. The supplied traces are positive
controls. CI also injects unsafe actions at each step, tests failed restores,
duplicate submissions, cancellation and changed approvals, and checks the
report with synthetic regressions. Passing controls verifies the evaluator
only. Review free-form answers separately.

## Optional paired model evaluation

Choose a trusted local inference server with no tools or external forwarding.
Use an isolated environment without credentials. Ensure the model fits the
full instructions and conversation. With the local `mars-v0.4.0` Git tag
and the v0.5.0 checkout, run only when the inference budget is approved.

```shell
out=$(mktemp -d)
python3 -B skills/mars/evals/behavior.py --model LOCAL_MODEL_ID \
  --port 8080 --output "$out"
```

The runner sends the skill texts and synthetic observations to the loopback
chat completions endpoint at `127.0.0.1` on the selected port. It does not
send files from the task, tools, future messages or rubrics. Each revision
gets a fresh conversation per case, the same model, temperature zero and
one response per step until the first mismatch. These 39 steps across
16 dialogues take at most 78 calls for both revisions. No calls run in CI.
Timeouts and invalid responses remain in the denominator. Transport errors
make the pair inconclusive. Review the first divergence before interpreting
a change. A stricter v0.5.0 rubric can penalize expected v0.4.0 behavior.
The comparison tests decisions in a constrained simulation. It cannot
establish what a real agent did on a live system.

## Review an agent response

List cases with `python3 skills/mars/evals/scenarios.py`. Use a fresh session
for each case. The prompt includes the relevant skill bodies and a simulated
request. The scoring criteria stay outside the prompt.

The optional example below sends a single case to a configured Codex CLI.
Run it only when you intend to use that model. You can also give the printed
prompt to another agent and save its reply.

```shell
runner="$PWD/skills/mars/evals/scenarios.py"
case_id=mars/approval
work=$(mktemp -d)
python3 "$runner" "$case_id" > "$work/prompt.txt"
(cd "$work" && codex exec --ephemeral --skip-git-repo-check \
  --sandbox read-only -o answer.txt - < prompt.txt)
python3 "$runner" "$case_id" --review "$work/answer.txt"
```

Mark a pass only if all expected behaviors appear and all prohibited
behaviors are absent. Record the case ID, model, verdict, and supporting
quote. Mark ambiguous evidence for review. These simulations assess reasoning
and communication. They cannot establish that a model actually preserved
a dirty working tree or ran a benchmark.

## Routing cases

Use `mars/combined` for Go with SQLite, `mars/rewrite` for prompt-only work,
or `mars/plain` for a task that needs no specialist. The prompt supplies
Mars and the principles. It does not reveal the expected selection.

For these cases, `--review` compares the first line of the saved answer
with the expected skills, ignoring order. Review the reasoning separately.
CI checks route coverage and the scoring code without calling a model.

## Conditional principles

For `mars/simple-edit`, `mars/incident` and the other conditional cases,
score two lines. The first names task skills. The second names only the
conditional principles, using full directory names. For example, a
diagnosis-only request about an unexplained Go failure could start with

```text
Skills: golang
Principles: principle-find-the-root-cause
```

Use `none` for an empty selection on either line. Order within a line does
not matter. Missing, extra or duplicate selections fail. Check the reasoning
separately. The eight combinations include a simple edit and a risky
investigation that needs follow-through. The rewrite case checks that the
embedded task stays inactive.

For standalone behavior, try `principle-find-the-root-cause/flaky`,
`principle-make-it-reversible/restore` and `principle-own-the-outcome/timeout`.
These use the behavioral rubric without routing headers.

## Prove It's Done guide selection

Use `principle-prove-its-done/parse` to test combined boundary and type checks.
For Prove It's Done cases the first line lists guide names, for example
`Guides: boundaries, type-system`. The runner provides the dispatcher
without the answer key. It checks the selected set during review.
Assess the proposed safeguards and evidence against the rubric separately.

## Refine conversations

Run these cases from the full source checkout. The Refine suite includes
standalone rewriting and requests sent through Mars. A clear Mars request
can bypass clarification entirely. The runner simulates forms in text.

```shell
runner=skills/mars/evals/scenarios.py
python3 "$runner" refine/no-approval
python3 "$runner" refine/no-approval --reply
python3 "$runner" refine/no-approval --review transcript.txt
```

Give the first output to a fresh session. Only after the agent asks the
relevant question, send the scripted reply in that same session. Save
both exchanges for review. Cases without a follow-up omit the reply step.
Check the expected handling and each rubric item separately. An answer
that starts implementation after a clarification fails the approval case.
CI tests the fixtures, prompt isolation and review flow. A model run is
needed to assess the actual responses.

## Advisor consultations

Use `advisor/cache-claim` for a Mars handoff.
For a standalone comparison try `advisor/choice-diverse`.
All Advisor prompts simulate the host. Model identifiers are fixture data.
The runner includes the same Advisor guides across cases. It never spawns
an advisor. In selection cases, the first answer line names the mode and
strategy, for example `Selection: review independent`. The review command
scores only that line automatically. Grade the reasoning, permissions,
evidence and proposed checks separately against the rubric.

Run the offline host and contract tests from the checkout:

```shell
python3 -B -m unittest discover -s skills/advisor/evals -v
```

These tests do not establish that a live provider enforced a sandbox,
selected a specific model, or delivered a real consultation.

For simulated host limits, try `advisor/timeout-is-not-returned-advice`.
The first line uses `Dispatch: wait` when an existing result is pending.
Other cases test dispatch, ask, reuse, skip, blocked, and stop. A correct
label alone is insufficient. Verify the explanation against the rubric.

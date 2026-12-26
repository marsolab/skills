# Evaluate Mars

Run from the repository root. CI validates the interfaces, skill references,
scenario inputs and offline plan controls. The browser check requires Chrome.

```shell
uv run --with pyyaml python -B -m unittest discover -s skills/mars/evals
uv run --with playwright python -B skills/mars/evals/check_plan.py
```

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

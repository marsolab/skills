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

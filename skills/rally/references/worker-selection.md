# Worker selection

## Discover workers

Inventory the environment that will launch the workers. Run the
[harness scanner](../scripts/discover-harnesses.py) once per run. Pass any
additional known command names or absolute paths from the user or host.

```sh
python3 "<rally-skill-dir>/scripts/discover-harnesses.py"
```

The scanner checks PATH and groups paths to the same executable. Keep the
verified command path for the worker terminal if its PATH differs from yours. Without Python,
use `command -v` for the candidates below and any explicitly configured CLI.
Check the host's agent tools for native workers, selectable models and effort
levels, permissions, and concurrency limits. Check the native host and CLI
separately, since they can expose different models or use different accounts.

Use installed version/help to identify plausible harnesses and verify the
launch flags. For staffing, check the candidates that could change the choice.
For an inventory-only request, check installed candidates and report their
readiness, eligible models or useful tiers, and any access gaps. Apply the
[OpenRouter free-only rule](#openrouter-free-only) to that inventory. Use
bounded, read-only metadata calls. Reuse findings within the same run and
refresh affected entries when the host, workspace, account, or available quota
changes. Keep discovery free of inference requests, credential changes,
workspace trust changes, and installs.

### Confirm access and capabilities

Check sign-in or local endpoint readiness and fetch account- or project-scoped
model listings where supported. Record each relevant route as installed,
configured, model-listed, verified by actual use, unavailable, or unknown,
with its source. A public catalog describes options. A configured credential
or account listing can support a staffing decision, while a successful real
assignment verifies the route on that account. Keep authentication failures
and hidden entitlement or quota visible. Record only status, model IDs, and
non-secret capabilities from probes.

| Harness | Where to check |
| --- | --- |
| Codex CLI | Check `codex login status` and the current model picker. For programmatic discovery use the local `codex app-server` stdio `model/list` request after initialization and close the process after receiving the list. Read the returned effort options and input types for that model. Verify selection against `codex exec --help`. [App Server model listing](https://learn.chatgpt.com/docs/app-server#list-models-modellist) |
| Claude Code | Check `claude auth status` and the account's model picker or approved model list. Verify the model alias, effort, print mode, and any budget controls in installed help. |
| Cursor Agent | Identify `cursor-agent` or `agent` with its help. Check `status` and `models` for the current account. Verify the meaning of any auto or parameterized model before choosing it. |
| OpenCode | Check the installed credential status command, for example `opencode providers list` or `opencode auth list`, and the project model picker. Use `opencode models [provider]` where supported. Confirm that the provider is connected and the model enabled in this project. Verify the model and variant with `opencode run --help`. [OpenCode model availability](https://opencode.ai/docs/models/) |
| Hermes | Use `hermes status` and, where supported, `hermes config get model --json` for the active route. Use the existing provider's catalog and verify single-run model/provider and effort options with installed help. The `hermes model` wizard changes defaults and belongs to setup. [Hermes model configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuring-models) |
| Pi | Use `pi --list-models` where supported and confirm provider availability. Verify `--provider`, `--model`, and `--thinking` in installed help before launching. |
| Other CLIs and local runtimes | Check executable help and primary documentation, then use the installed catalog or endpoint's metadata. Confirm that the harness can drive the backend with the needed tools and permissions. |

Limit network metadata lookups to existing authorized accounts and endpoints.
When the best eligible route lacks an account-scoped model list, use the
configured route on a bounded useful assignment if its access, spending and
data handling are permitted. Treat the launch as unverified until it works.

## Match the assignment

1. Filter by the user's constraints, including model approvals, permitted data
   destinations, budget, and deadline. Require the capabilities the work
   actually needs, such as image input, context size, workspace access,
   effective permission controls, testing tools, or resume support. Apply
   restrictions to aliases, automatic routing, fallbacks, and native children.
   For OpenRouter, use the [free-only rule](#openrouter-free-only).
2. Compare plausible eligible routes before choosing. When more than one can
   meet the criteria, compare a lower-cost route and a capable alternative
   using current account and harness evidence. Treat a different harness
   using the same backend and account as sharing the same quota. Use a
   different model family or toolset when that improves the result, for
   example when a visual reviewer needs image input or an independent reviewer
   can bring evidence the implementation worker missed.
3. Choose the lowest expected total cost that can meet the acceptance
   criteria. Include input, output, and reasoning tokens, latency, and likely
   rework. Estimate cost using the actual billing route and available quota.
   For routine checks and bounded edits, prefer fast models and low or
   default effort. Use moderate reasoning when several components interact.
   Choose premium models or high effort when a specific risk, difficult
   requirement, or observed failure justifies the extra cost. Record what the
   less expensive route would miss or the rework it would likely incur.

Use per-run model and reasoning controls where supported. Prefer exact
discovered model IDs or verified aliases. An unset effort or automatic
route is suitable only when its documented behavior fits the constraints.
Record `default` when effort is inherited and `unknown` when the runtime gives
no evidence about the effective setting. Retain the same checks regardless of
which route was selected.

### OpenRouter free-only

- Pin `openrouter/free` or a specific model with verified zero inference cost.
  For a specific model, check the exact ID in the current OpenRouter catalog
  and verify zero pricing for input, output, and other charges applicable to the
  request. This includes `:free` variants and other verified zero-priced models.
  Use the harness's provider/model syntax to select the exact upstream ID.
  [Free Models Router](https://openrouter.ai/openrouter/free).
  [Free model catalog](https://openrouter.ai/collections/free-models).
- Apply the same rule to retries, automatic routing, fallback lists,
  auxiliary models, and native subagents. Pin eligible IDs or disable those
  routes for the run. Keep billed OpenRouter plugins and server tools disabled.
  [OpenRouter plugins](https://openrouter.ai/docs/guides/features/plugins/overview).
- If the harness cannot guarantee free-only routing or free capacity runs out,
  choose another eligible route or report the blocker. Record the selected
  OpenRouter ID and any effective model and usage cost the harness reports.

## Control spend during execution

- Give workers the relevant files, constraints, and checks. Share artifact
  paths and small handoffs with the next worker. Allocate budget and
  concurrency across descendants and retries. Use native spending limits
  where available for the selected billing route. If a hard limit cannot be
  respected with the available evidence and controls, use another eligible
  route or get a budget decision.
- When a route is denied or fails a check, capture the reason and reuse its
  partial work. Choose a compatible fallback for access, tool, or quota
  failures. Increase effort or change models for a demonstrated reasoning
  gap, within the remaining budget. Stop when acceptance checks pass.
- Keep a compact staffing record per assignment with the harness, provider
  and model, requested and observed effort, evidence of access, capability
  fit, estimated billing or quota, and the reason for the choice. Record
  actual usage when the harness exposes it and carry it into the next
  assignment's estimate. Mark unavailable estimates and effective settings
  as unknown.

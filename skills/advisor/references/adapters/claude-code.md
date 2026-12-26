# Claude Code

Inspect the current Agent tool and available subagent descriptions.
Choose an existing profile suited to the question. Check its actual tool
allowlist, permission mode, model inheritance, overrides, and effort support
against [model selection](../model-selection.md).

- For source inspection, consider Explore if its effective access and model
  fit. For design questions check the available planning profile. Built-in
  names can be overridden. Shell or MCP access can allow side effects even
  without a file editing tool.
- Use a fresh subagent with a self-contained
  [brief](../consultation.md#brief-template) for independent work. Do not
  fork the parent conversation or resume a reviewer who saw the verdict.
- Use a foreground result for a blocking decision. For background work,
  keep the task handle and obtain the completed text before acting.
  Reuse the same task for follow-up when supported.

Do not start a replacement CLI session, edit agent definitions, or set
environment overrides. If the required model, isolation, or result channel
is unavailable, report the limitation. Follow [verification](../verification.md).

[Claude Code subagent documentation](https://code.claude.com/docs/en/sub-agents)

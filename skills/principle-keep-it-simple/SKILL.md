---
name: principle-keep-it-simple
description: >-
  Choose the simplest approach that satisfies current requirements.
  Use when comparing designs, considering a dependency or abstraction,
  or reviewing a change for unnecessary complexity.
metadata:
  version: "0.5.0"
---

# Keep It Simple

## Intent

Solve today's problem with the least complexity to operate and maintain.

## When to apply

Use when selecting an approach and before adding code, dependencies, or
architecture. Revisit the decision if the implementation grows.

## How to apply

**Subtract Before You Add.** Look for a smaller problem first.

**Laziness Protocol.** Check these options in order. Stop when one meets
all requirements at an acceptable maintenance cost.

1. Verify whether the required behavior already exists.
1. Remove a redundant step or rule if it is safe to do so.
1. Change an existing setting.
1. Reuse code that already handles the case.
1. Use the standard library.
1. Write a small local solution.
1. Justify any new dependency or abstraction with a concrete need and
   the cost of maintaining the alternatives.

## Compare the full cost

Prefer the project's established approach when it fits. Compare setup,
operation, upgrades, removal and recurring work for users. Include recovery
cost and the burden of manual steps. A shorter implementation can move
complexity to every operator. Reject shortcuts that weaken guarantees.

For a dependency, name the missing capability, maintenance owner, update
burden and exit path. For a general interface, show distinct present uses
or a concrete constraint. Otherwise keep the solution specific.

## Common mistakes

Avoid speculative features, unused extension points, and abstractions for
architectural symmetry. Never trade correctness, security, or reliability
for fewer lines. A maintained library can be simpler than custom code.

## Verification

Check the chosen option against the original requirements. Explain which
constraint makes a more complex option necessary if you select one.

## Examples

See [simplification examples](references/examples.md).

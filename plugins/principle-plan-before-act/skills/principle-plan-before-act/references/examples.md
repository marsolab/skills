# Plan Before Act examples

## Unknown goal

**Avoid.** Assume that faster means a lower average latency.

**Prefer.** Check existing benchmarks. Ask which workload and percentile
matter if the project does not define them.

## One viable path

**Avoid.** Offer a new service to fix a label typo.

**Prefer.** Propose correcting the label and checking the rendered text.
For a directly requested, safe local typo, use Quick and check the diff.
If the label is a public identifier, plan compatibility before editing.

## A measurable goal

**Avoid.** Ask for the target p95 again.

**Prefer.** Read the agreed workload. If the current p95 meets the target,
show the measurement and ask what remains unresolved before adding
infrastructure.

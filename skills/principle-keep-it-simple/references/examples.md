# Keep It Simple examples

## Existing setting

**Avoid.** Build a scheduler to change a daily report to weekly.

**Prefer.** Check the existing schedule setting. Use the weekly setting
if it preserves the expected timezone and delivery behavior.

## Real constraints

**Avoid.** Write a custom CSV parser to save a dependency.

**Prefer.** Use the standard CSV reader if it handles the required dialect.
Check quoted commas and embedded line breaks.

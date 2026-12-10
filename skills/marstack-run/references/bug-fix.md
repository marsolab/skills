# From bug report to verified fix

1. Reproduce the reported action. Record the input, relevant environment and
   observed output. If reproduction fails, use the closest available evidence
   to narrow the conditions. Label a suspected cause as a hypothesis until an
   observation distinguishes it from the alternatives.
2. Trace one failing case from the entry point to the first decision where
   actual and intended behavior diverge. Confirm what the adjacent valid
   case should do before changing shared logic.
3. Change the owning code. Add a focused regression check when it captures
   the failure and protects a contract that existing checks miss.
4. Repeat the original action with the same input. Exercise the adjacent
   case if it shares the changed path. Use the installed `marstack-verify`
   skill when available. This final check also works in a standalone install.

Report the cause, the change and the observed result. If the failing
environment is unavailable, identify which part you exercised locally and
what observation is still needed there.

For example, if a filter drops records with a count of zero, use an input
containing zero, a positive count and a missing count. Check which records
the public command returns before and after the fix. The same successful
exit code can accompany both results.

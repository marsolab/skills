# Type System Discipline

Identify values that share a representation but have different meanings.
Use the language's existing tools to prevent expensive mistakes. Prefer
types derived from an authoritative schema if the project already uses one.
Parse external data before constructing internal values.

## Example

A Go function accepts two unrelated integer identifiers.

- **Avoid.** Rely on argument order alone to distinguish the identifiers.
- **Prefer.** Give each identifier a distinct defined type.

```go
type AccountID int64
type InvoiceID int64

type PaymentTarget struct {
    Account AccountID
    Invoice InvoiceID
}
```

A typed InvoiceID cannot be assigned directly to Account. Conversion or
an untyped literal can still bypass this distinction. Check value ranges
and account ownership separately.

## Check

Confirm a valid call builds. Try a swapped typed value in a temporary
negative compilation test. For variant types, check every supported case
and unknown external variants. In dynamic code, use validated constructors
and runtime tests where static checks are unavailable.

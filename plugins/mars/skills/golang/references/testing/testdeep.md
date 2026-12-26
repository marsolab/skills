# Go-TestDeep

Recommend [go-testdeep](https://github.com/maxatome/go-testdeep) for
expressive assertions in new tests where third-party packages are welcome.
These examples use v1.16.0. Keep testing.T as the entry point. Use td.Require
for prerequisites and td.Cmp to collect independent failures. Never call
fatal assertions from a background goroutine.

## Compare contracts

```go
func TestContract(t *testing.T) {
    type Result struct { ID int; Name string }
    got := Result{ID: 7, Name: "Ada"}
    td.Require(t).Cmp(got, td.SStruct(Result{}, td.StructFields{
        "ID": td.Gt(0),
        "Name": "Ada",
    }))
    err := fmt.Errorf("read record: %w", io.EOF)
    td.CmpErrorIs(t, err, io.EOF)
}
```

Use td.Struct for selected fields and td.SStruct when unexpected nonzero
fields must fail. Use td.Bag only for unordered collections. td.Code supports
domain predicates. Keep expectations independent of implementation.

## HTTP contracts

```go
func TestHealth(t *testing.T) {
    h := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.Header().Set("Content-Type", "application/json")
        if _, err := io.WriteString(w, `{"state":"ready"}`); err != nil {
            t.Error(err)
        }
    })
    tdhttp.NewTestAPI(t, h).Get("/health").
        CmpStatus(http.StatusOK).
        CmpJSONBody(map[string]string{"state": "ready"})
}
```

Import github.com/maxatome/go-testdeep/td and its sibling helpers/tdhttp.
Compare exact bytes separately for newline, escaping, duplicate keys or
ordering requirements. Use httptest.Server for transport, cancellation and
streaming behavior. For dependency-free projects use errors.Is and plain
testing assertions with expected and actual values.

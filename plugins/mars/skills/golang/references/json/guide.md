# JSON v2

Use encoding/json/v2 in project-owned code. Confirm [API compatibility](compatibility.md)
before [migrating](migration.md). Test [wire contracts](wire-contracts.md)
separately from domain validation. See [streaming](jsontext.md) and
[custom methods](custom-marshaling.md) for specialized paths.

Marshal and Unmarshal handle bytes. MarshalWrite and UnmarshalRead handle
one value on a writer or reader. UnmarshalRead consumes through EOF. Bound
untrusted inputs first. Decode into a fresh DTO, validate required fields
and reject unexpected nulls before passing values to the service. Reject
unknown members only when the protocol requires it. Buffer small responses
before committing HTTP status to handle encoding failures cleanly.

```go
type Envelope struct {
    Items []string `json:"items"`
}

func encodeEnvelope(v Envelope) ([]byte, error) {
    return json.Marshal(v, json.FormatNilSliceAsNull(true))
}

func decodeEnvelope(r io.Reader) (Envelope, error) {
    var v Envelope
    err := json.UnmarshalRead(r, &v, json.RejectUnknownMembers(true))
    return v, err
}
```

This example preserves null for nil slices. Scope compatibility options
carefully because they also affect nested data. Discard partial output and
partially populated values following an error.

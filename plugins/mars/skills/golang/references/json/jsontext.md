# Streaming values

Use encoding/json/jsontext.Decoder with UnmarshalDecode for consecutive
values. At a record boundary only a clean io.EOF ends the stream. Reject
truncation, limit record size and check cancellation between values.

```go
func consume(r io.Reader, visit func(Envelope) error) error {
    decoder := jsontext.NewDecoder(r)
    for {
        var item Envelope
        err := json.UnmarshalDecode(decoder, &item)
        if err == io.EOF {
            return nil
        }
        if err != nil {
            return fmt.Errorf("decode record: %w", err)
        }
        if err := visit(item); err != nil {
            return err
        }
    }
}
```

For strict NDJSON enforce one complete value per bounded line. A JSON
sequence decoder alone accepts other whitespace. On output use MarshalEncode
with a shared encoder and verify framing. Propagate encoder and buffered
Flush errors. Stop after a partial write. For token-level processing bound
depth and retain copies of borrowed data before advancing.

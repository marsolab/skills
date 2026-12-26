# Ownership and cancellation

Design from the consumer backwards. Specify what happens when it exits
early, who cancels producers and who waits for the last sender. For bounded
queues choose an explicit policy for saturation (block with context, reject,
or coalesce). Budget items in bytes as well as count.

## Fan-out and fan-in

For streaming input use a finite set of workers. Own producer and workers
under one cancellation scope. Select on cancellation during both receive
and send. Wait for all workers in a separate coordinator before closing
results. Consume results concurrently with production. Waiting first can
deadlock on a full results queue. On early exit cancel and join. Keep the
original failure separate from sibling cancellation.

- WithCancelCause preserves the initiating error through context.Cause.
  The first cancellation wins. Release derived contexts on every path.
- AfterFunc can wake blocking operations, for example by setting an I/O
  deadline. Its stop function does not wait for a running callback. Join
  that callback before resetting a deadline or returning pooled state.
- WithoutCancel retains values and removes cancellation and deadline.
  Use only for explicitly owned follow-up work, add a new finite timeout
  and ensure inherited values are appropriate. Never detach work silently.

## Synchronization

Use a lock for compound invariants. Publish immutable snapshots with
atomic.Pointer or atomic.Value only after complete initialization. Deep
copy mutable maps and slices as needed. Atomic counters do not establish a
consistent view across multiple fields. Never copy locks or typed atomics
after use. See the [memory model](https://go.dev/ref/mem).

OnceValue and OnceValues cache the result including errors and replay panics.
Avoid caching transient startup failures indefinitely. Document lock order
and do not invoke unknown callbacks while holding locks. A nonpositive
concurrency limit needs explicit validation. Test canceled admission,
early exit, stalled downstream and concurrent shutdown under -race.

## Consumer with backpressure

```go
func drain(ctx context.Context, jobs <-chan int,
    work func(context.Context, int) error) error {
    for {
        select {
        case <-ctx.Done():
            return ctx.Err()
        case job, ok := <-jobs:
            if !ok {
                return nil
            }
            if err := ctx.Err(); err != nil {
                return err
            }
            if err := work(ctx, job); err != nil {
                return err
            }
        }
    }
}
```

Use a bounded number of consumers. Their owner cancels the producer on
failure. The producer closes jobs after its last send. A closed channel
returns immediately, so ignoring ok can spin forever.

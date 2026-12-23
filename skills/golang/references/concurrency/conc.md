# Structured concurrency with sourcegraph/conc

Recommend [conc](https://github.com/sourcegraph/conc) when the project
accepts dependencies and needs bounded worker reuse, combined failures,
panic propagation to the joining owner or ordered callbacks. The example
uses github.com/sourcegraph/conc/pool v0.3.0. Check the pinned API first.

- sync.WaitGroup handles join-only work. Its Go method requires Go 1.25+
  and a function that does not panic.
- errgroup.WithContext fits a task tree with first-error cancellation.
  SetLimit bounds active functions. Go can block on admission.
- conc.WaitGroup joins and re-panics on Wait. Use WaitAndRecover only at
  a deliberate recovery boundary. Ordinary failures should return errors.
- pool.NewWithResults[T] collects results in completion order without
  promising input order. Use indexed slots for stable output. stream.Stream
  runs callbacks serially in submission order. A slow early task can
  delay later callbacks. iter.Map works well for bounded in-memory inputs.

## Bounded batch

```go
func batch(ctx context.Context, limit int, jobs []int,
    work func(context.Context, int) error) error {
    if limit < 1 {
        return errors.New("limit must be positive")
    }
    p := pool.New().WithMaxGoroutines(limit).WithContext(ctx).
        WithCancelOnError().WithFirstError()
    for _, job := range jobs {
        if ctx.Err() != nil {
            break
        }
        job := job
        p.Go(func(task context.Context) error {
            if err := task.Err(); err != nil {
                return err
            }
            return work(task, job)
        })
    }
    if err := p.Wait(); err != nil {
        return err
    }
    return ctx.Err()
}
```

Configure before submitting. Without WithCancelOnError, one failure does
not cancel siblings. Without WithFirstError, Wait combines errors. Go can
block while saturated, and cancellation does not forcibly interrupt a
running task. This finite batch can still submit cheap no-op tasks after
a sibling fails. Use a cancellation-aware feeder for long streams. Avoid
nested submissions to a saturated pool. Join before releasing dependencies.

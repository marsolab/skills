# Operational signals

Start with a user-visible operation and a concrete failure question.

- Track request rate, error ratio and duration (RED) at service boundaries.
  Use a latency histogram with buckets around the objective. Aggregate
  buckets across replicas before estimating percentiles. Record timeout,
  cancellation and overload explicitly. Include queue and pool acquisition
  time in end-to-end measurements.
- Track utilization, saturation and errors (USE) for constrained resources.
  Compare CPU quota, memory limit, goroutines, queue depth, DB wait counters
  and outbound connection pressure over the same interval. Use deltas for
  cumulative counters and handle restarts.
- For Prometheus use a registry owned by the process, predeclare stable
  label sets and bound cardinality. Use route templates, methods and status
  classes. Keep request IDs, raw URLs and tenant IDs out of metric labels.
- For OpenTelemetry extract and inject trace context at trusted boundaries.
  Propagate context through handlers, SQL calls, jobs and HTTP clients.
  End spans on all paths, record sanitized errors and set failure status
  deliberately. Link asynchronous work where a parent relationship misleads.
  Review sampling, exporter queue loss and bounded flush on shutdown.
- Attach trace and request IDs to typed slog records where permitted. Test
  derived loggers, redaction and propagation using in-memory exporters or
  handlers. Keep debugging endpoints on a protected listener.
- Discover supported runtime/metrics names with metrics.All. Compare live
  heap, allocation rate, GC pauses and scheduler latency with profiles.
  Confirm unit and kind before reading a value. Avoid reusing samples while
  another reader observes them.

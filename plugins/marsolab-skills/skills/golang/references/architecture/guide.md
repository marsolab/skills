# Design and evolution

Trace a concrete operation from the entrypoint through validation, domain
rules, persistence and external effects. Record owners of state, goroutines,
transactions and cleanup. Add a boundary where a dependency or invariant
actually changes. A small package with explicit functions is often enough.

- Build services from concrete dependencies in main. Accept small interfaces
  at the consumer. Avoid leaking driver types and transport status codes
  into domain logic. Translate errors at the boundary that knows the contract.
- Identify public callers before changing signatures, method sets, zero
  values, error matching, serialization or CLI exit codes. Test an external
  consumer package. Stage compatibility shims with a removal condition.
- For stateful changes plan mixed-version operation, failure recovery,
  idempotency and rollback before switching writers. Put irreversible effects
  after commit and use durable outbox records when delivery matters.
- Start consumers only after their dependencies are ready. On startup failure
  unwind initialized resources in reverse order. On shutdown fail readiness,
  stop intake, drain work and close stores last. Allocate one total deadline
  across components and surface cleanup errors alongside the initiating cause.

For design reviews report concrete failure scenarios, evidence and trade-offs.
Compare capacity, operational complexity, migration cost and testability.
Avoid package trees or service boundaries without a demonstrated need.

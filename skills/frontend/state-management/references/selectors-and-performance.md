# Normalization, Selectors, and State Performance

## Normalization and Selectors

Normalize relational client-owned data when entities repeat across views and independent updates need one identity. Typical shape: entity tables keyed by ID plus ordered ID lists. Do not normalize small, nested, read-only server responses without an update or lookup benefit.

Selectors:

- encapsulate reads and derived policy;
- accept explicit parameters;
- return stable references only when consumers benefit;
- avoid allocating new arrays/objects on every subscription if equality depends on identity; and
- remain pure.

Memoized selectors need cache scope appropriate to parameters and store instances. A single-entry cache can thrash across many component instances; an unbounded cache can leak memory.

## Performance

Diagnose whether the cost is update frequency, subscription breadth, selector work, object churn, provider reach, data volume, serialization, or DOM rendering.

- Subscribe to the smallest meaningful slice.
- Keep state local to avoid unrelated subscribers.
- Batch coherent updates through supported mechanisms.
- Preserve structural sharing for unchanged branches.
- Avoid selectors that scan huge collections for every consumer.
- Bound caches and histories.
- Use normalized entities or indexes when measured access patterns justify them.

Do not add a global store to improve performance without a trace. External stores can reduce some renders while adding subscription and consistency complexity.

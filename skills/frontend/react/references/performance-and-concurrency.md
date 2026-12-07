# React Suspense, Concurrency, and Performance

## Suspense and Lazy Loading

Use `lazy` to defer component code that is expensive and not needed initially. Place `Suspense` around a meaningful region whose supported data or code can suspend.

- Keep navigation and task context visible while a region waits.
- Make fallback dimensions stable and accessible.
- Avoid a boundary so high that one slow leaf replaces the whole page.
- Avoid many tiny fallbacks that produce visual noise.
- Use transitions to retain already revealed content during non-urgent updates when appropriate.
- Let the active framework define data-fetching integration; arbitrary Effect fetches do not activate Suspense.

Suspense does not catch errors; pair it with an appropriate error boundary when failure is possible.

## Concurrency and Responsiveness

Urgent updates such as typing and direct manipulation should remain immediate. Use a Transition for non-urgent rendering work whose pending state and interruption semantics are acceptable. Use a deferred value when a slower subtree may lag behind a rapidly changing input.

- Do not use a Transition to control text input state.
- Show pending feedback without hiding already useful content.
- Expect transition work to be interrupted and restarted; render and state transitions must remain pure.
- Preserve ordering and correctness for asynchronous actions according to the installed API; not every custom async wrapper handles ordering automatically.

Concurrency changes scheduling, not computational cost. Reduce or partition expensive work if total main-thread time remains excessive.

## Performance and Memoization

Profile production builds with React DevTools and browser tools. Determine whether cost comes from component execution, DOM changes, layout/paint, effects, data transformation, or third-party work.

Before memoizing:

1. remove unnecessary Effects and cascading updates;
2. keep state local and children compositional;
3. fix unstable keys and overly broad context;
4. reduce expensive work and data volume; and
5. measure the remaining component path.

Use `memo` when a component rerenders often with equal props and its render is demonstrably expensive. Use `useMemo` for an expensive calculation or required stable value, and `useCallback` when function identity matters to an optimized child or dependency.

Inspect whether React Compiler is enabled. Stable React Compiler can apply automatic memoization; for new compiled code, prefer pure idiomatic React and rely on compiler analysis unless precise control is needed. Preserve existing manual memoization unless measured testing supports removal, because compilation output and dependency identity can change.

Memoization has comparison, memory, dependency, and maintenance cost. It does not fix impure rendering or incorrect Effects.

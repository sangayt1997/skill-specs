# State Ownership and Library Migration

When changing ownership or libraries:

1. Characterize current behavior and state lifetime.
2. Define the destination authority and contract.
3. Move one vertical slice with an adapter at the old boundary.
4. Keep writes flowing to one authority; avoid indefinite bidirectional sync.
5. Migrate persistence with versioned read/transform/write or safe discard.
6. Measure bundle, rerender, network, and user-flow effects.
7. Remove old providers, subscriptions, hydration data, storage keys, and adapters after exit criteria.

Do not combine a state-library migration with unrelated visual redesign or API rewrite unless coordinated explicitly.

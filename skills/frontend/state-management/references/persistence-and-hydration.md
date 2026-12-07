# State Persistence, Browser Storage, and Hydration

## Persistence and Browser Storage

Choose persistence by value and scale:

- URL for shareable navigable state;
- server profile for cross-device durable preferences and authoritative records;
- cookie for small request-visible values with appropriate security properties;
- session storage for tab-scoped disposable values;
- local storage for small origin-scoped preferences that tolerate synchronous access and eviction; and
- IndexedDB for larger structured, indexed, transactional, asynchronous local data.

Browser storage is user-controlled, origin-scoped, quota-limited, evictable, unavailable in some modes, and readable by scripts with origin access. Do not store secrets or assume durability.

For persisted state:

- define a schema version and migration or discard path;
- validate on read and handle corrupt, missing, old, or future data;
- namespace keys by application and identity where necessary;
- bound size and retention;
- clear identity-specific data on logout/account switch;
- coordinate multiple tabs through supported events or channels when required;
- handle quota and denied-access failures; and
- avoid synchronous large serialization on the main thread.

Do not persist an entire global or query cache by default. Select fields, redact sensitive data, set maximum age, and use a build/schema buster when incompatible releases must discard it.

## Server Rendering and Hydration

Never share per-request state through a module-global store on the server. Create isolated store/cache instances per request and send only authorized serializable state to the client.

- Ensure server and client initial snapshots match.
- Do not read browser storage during server render.
- Reconcile persisted client preferences after hydration without creating misleading flashes where possible.
- Keep hydration payload minimal and escape it safely.
- Preserve timestamps/freshness metadata for dehydrated server queries.
- Understand whether framework server components and client caches can diverge after client refetch.

If the same data renders in both a server component and a client query cache, define which layer revalidates the server output; otherwise counts or summaries may become inconsistent.

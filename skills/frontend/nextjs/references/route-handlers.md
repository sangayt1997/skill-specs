# Next.js Route Handlers

Use Route Handlers for externally callable HTTP endpoints, webhooks, browser-specific API needs, streaming responses, or protocol boundaries.

For each handler:

- support only intended methods;
- authenticate, authorize, validate, and rate-limit as required;
- define content type, status codes, errors, and cache headers;
- bound body size, processing time, and downstream concurrency;
- verify webhook signatures against the raw body where required;
- implement idempotency and replay protection for retried events;
- avoid leaking internal exceptions or secrets; and
- choose runtime APIs compatible with deployment.

Route Handlers are public-facing endpoints even when only the frontend currently calls them. Test them as contracts.

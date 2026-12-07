# Next.js Performance and Navigation Accessibility

## Accessibility and Navigation Experience

Preserve native elements and progressive enhancement across server and client rendering. Manage title, focus, announcements, and scroll on client navigation according to user needs. Ensure loading, errors, not-found, redirects, and streamed content are understandable with assistive technology.

Hydration must not replace correct server semantics, reorder focus, or render materially different content. Test without JavaScript where essential functionality is expected to remain available, and test keyboard operation before and after hydration.

## Performance

- Keep client boundaries narrow and inspect production client bundles.
- Fetch near the data source and parallelize independent work.
- Stream meaningful regions without causing layout shift or announcement noise.
- Avoid broad providers high in the tree when only a leaf needs context.
- Dynamically import expensive client-only features users may not open.
- Use Next.js image, font, script, and link behavior deliberately rather than mechanically.
- Measure server time, cache hits, RSC payload, HTML, JavaScript, hydration, Web Vitals, and route navigation.

For trace-driven optimization (use `frontend-performance`). Do not enable caching or partial rendering without a freshness and invalidation model.

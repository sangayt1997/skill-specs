# Next.js Metadata, Images, Fonts, Scripts, and Links

Confirm each API against the installed version's documentation before use.

## Metadata, Search, and Sharing

- Give each route a descriptive title and metadata derived from authorized, cache-correct data.
- Use static metadata when fixed and dynamic generation only when needed.
- Define canonical URLs, robots behavior, sitemap, icons, manifests, and social images through supported conventions.
- Ensure dynamic metadata does not create avoidable request waterfalls.
- Escape or serialize structured data safely; never concatenate untrusted JSON-LD.
- Keep private, preview, parameterized, and duplicate routes out of indexes as required.

Metadata is part of rendering and caching. Verify output for direct requests, missing records, alternate locales, and deployed base URLs.

## Images, Fonts, Scripts, and Links

Use framework components when they provide correct optimization for the deployment model.

- Provide accurate image dimensions, responsive `sizes`, meaningful alt text, and priority only for likely critical images.
- Configure allowed remote image sources narrowly and protect transformation endpoints from abuse.
- Subset and preload only fonts needed for the initial route; verify fallback and layout stability.
- Load third-party scripts with a strategy matched to criticality, consent, and main-thread cost.
- Use framework links for internal navigation while preserving standard modifier-click, new-tab, focus, and URL behavior.

Do not assume files in `public` receive immutable caching; version cache-sensitive assets or configure delivery deliberately.

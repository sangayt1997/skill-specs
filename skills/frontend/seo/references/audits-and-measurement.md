# SEO Audits and Measurement

Define the property, hostnames, environment, date range, markets, search engines, page types, business outcomes, crawl scope, and access available. Do not imply complete coverage from a sample; disclose URL sources, exclusions, authentication limits, rendering mode, user agent, and data-source limitations.

Prefer evidence in this order when applicable:

1. Live HTTP responses, rendered pages, templates, logs, and configuration.
2. Search-engine webmaster tools for queries, clicks, impressions, indexing, canonicals, and enhancements.
3. Analytics and conversion systems for visitor behavior and outcomes.
4. Crawl datasets and validators for reproducible site-wide patterns.
5. Current search-result observations for presentation and result-type context.
6. Third-party estimates for directional discovery, labeled with provider and limitations.

Do not treat third-party traffic, search volume, authority, or difficulty scores as ground truth. Search Console and analytics measure different stages and may legitimately disagree.

## Diagnose in Dependency Order

Check availability, discovery and crawl, rendering, indexability and canonicalization, search presentation, content and architecture, then experience and business outcomes. A validator warning is not automatically an SEO defect; show how the condition affects discovery, comprehension, eligibility, visitors, or business results.

For a traffic change, verify tracking and reporting first. Compare equal and year-over-year periods, segment by query, page, country, device, search type, and appearance, and distinguish impressions, clicks, click-through rate, position, sessions, and conversions. Check releases, migrations, redirects, canonicals, robots directives, outages, inventory, demand shifts, SERP changes, and representative affected and unaffected URLs before attributing the change to an algorithm update. Temporal coincidence does not establish causation.

## Prioritize Findings

Use scope, severity, user and business impact, evidence strength, confidence, effort, dependencies, reversibility, regression risk, and time sensitivity. Reserve `critical` for evidenced broad failures such as accidental blocking, destructive redirects or canonicals, widespread server failure, or policy and security exposure. A missing optional tag, title-length heuristic, or minor schema suggestion is not critical.

Group repeated template defects into one root-cause finding with representative URLs and estimated reach. Separate confirmed defects, likely issues, hypotheses, and opportunities. Each recommendation should identify the exact condition, expected mechanism, owner, dependencies, acceptance check, rollback consideration, metric, and evaluation window.

## Measure Outcomes

Choose metrics based on the page's role: indexed canonical coverage, crawl or rendering errors, impressions, search appearances, clicks, click-through rate interpreted with position and layout, qualified engagement, task completion, leads, sales, subscriptions, support deflection, corrections, complaints, or template error rates.

Record the baseline, release date, comparison method, segmentation, confounders, and minimum observation window. Rankings are volatile and personalized; do not use a single rank as the sole success measure. Verify deployed output, allow realistic crawl and indexing time, and do not imply that repeated recrawl requests guarantee faster inclusion.

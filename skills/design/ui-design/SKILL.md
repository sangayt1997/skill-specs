---
name: ui-design
description: Design, implement, or audit user interfaces as a system - design tokens (color, type, spacing, radius, elevation, motion), typography and color with contrast checks, hierarchy, layout grids, density, interaction states, responsive layouts, design-to-code fidelity from Figma or screenshots, component libraries, and heuristic UI audits. Use for design systems, theming, dark mode, spacing scales, or UX reviews. Not for generic or template-looking UI critique (use `anti-ai-slop`), WCAG audits (use `accessibility`), or code structure (use `frontend-architecture`).
---

# UI Design

Produce interfaces whose visual decisions come from a small, explicit system rather than per-screen guesses: tokens, type and color roles, layout rules, and a complete state model, implemented with fidelity to the source design. For audits, hand back prioritized, evidence-backed findings with the smallest coherent fix for each.

## Working method

1. Discover what already exists before proposing anything: token files (CSS custom properties, Tailwind/theme config, style-dictionary JSON, platform theme objects), component library, Storybook or catalog, Figma variables/styles if provided, brand guidelines, and rendered screens. Note inconsistencies (hard-coded hex values, one-off spacing, duplicate components).
2. Establish the task context: users, primary jobs, frequency, device mix, information density, and the surfaces in scope. For a bug-level request, stay at that level.
3. Decide whether the work fits the current system, extends it, or requires changing it. Prefer extending; changing a shared token or primitive is a cross-cutting change that needs an impact list and explicit agreement.
4. Define or map tokens in layers (primitive -> semantic -> component) and express every new value in that system.
5. Specify hierarchy, layout, and all interaction states before styling details. Use realistic content, including long, missing, and localized strings.
6. Implement with the project's styling approach and components; do not introduce a new CSS framework, icon set, or font without authorization.
7. Verify rendered output at the supported breakpoints, themes, and states; compare against the source design where one exists.
8. Report decisions, deviations from the source, system changes, and what was checked versus only recommended.

## Guardrails

- MUST reuse existing tokens and components when they fit; a new value requires a stated reason that the system cannot express it.
- MUST NOT silently change shared tokens, theme values, or primitives that other screens consume; list affected consumers first.
- MUST meet contrast requirements for text, icons, focus indicators, and state changes in every theme shipped. Measure, do not eyeball.
- MUST keep visible focus and keyboard operability when restyling; defer detailed WCAG work to `accessibility`.
- SHOULD treat design files as intent, not pixel law: when a spec conflicts with the system, accessibility, or real content, surface the conflict instead of hard-coding the spec.
- MUST NOT invent product facts, metrics, or testimonials to fill a layout; use clearly provisional content.
- MUST NOT claim visual verification (screenshots, browser checks, contrast measurements) that was not actually performed.
- MAY propose a broader redesign, but only deliver it when asked.

## Design tokens

Structure tokens so that intent, not raw value, is what components reference:

- **Primitive**: the raw palette and scales (`blue-600`, `space-4`, `radius-2`). No component references these directly.
- **Semantic**: roles mapped to primitives (`color-text-primary`, `color-bg-surface`, `color-border-subtle`, `color-action-primary`, `color-feedback-danger`, `space-stack-md`). Themes (light, dark, high-contrast, brand) swap at this layer.
- **Component**: optional overrides for a specific primitive (`button-primary-bg`) only when a component must diverge from the semantic default.

Scales to define, each small and justified:

- **Spacing**: a base unit (commonly 4 or 8) with a limited set of steps. Spacing between related items must be smaller than spacing between groups.
- **Type**: a modular or hand-tuned scale with named roles (display, heading levels, body, label, caption, mono/data). Pair each size with line height and weight; prefer rem units so user text scaling works.
- **Radius**: two to four steps used consistently by component size.
- **Elevation**: a few levels tied to meaning (raised, overlay, modal), not decoration. In dark themes, elevation often reads better as lighter surfaces than as shadows.
- **Motion**: durations and easings by purpose (feedback, transition, emphasis) with a reduced-motion alternative.

Failure modes: semantic names that encode values (`color-blue-text`), tokens per screen, dark mode created by inverting primitives, and two parallel token systems after a partial migration. When migrating, map old to new and remove the old path; do not leave both live without a plan.

## Typography and color

- Limit families (usually one or two) and weights; each weight must have a role.
- Set body text for reading: comfortable measure (roughly 45-80 characters), adequate line height, and no light weights at small sizes.
- Use tabular numerals for aligned figures and data tables.
- Build color by role: surfaces, text levels, borders, actions, and feedback (info, success, warning, danger). Each role needs a value for every theme and for hover/active/disabled where relevant.
- Never encode meaning by color alone; pair with text, icon, or shape.
- Verify contrast numerically with a tool or computed ratio: WCAG 2.x AA is 4.5:1 for body text, 3:1 for large text and for non-text UI such as borders of inputs and focus rings. Check text on every surface it can appear on, including tinted and disabled states.

## Hierarchy, layout, and density

- Decide what must be seen first, second, and on demand, then express it with size, weight, position, and contrast before adding color or containers.
- Use a layout grid or a consistent set of content widths; align to it. Inconsistent left edges are a common source of visual noise.
- Group by proximity and alignment before boxes and borders.
- Match density to the task: operational tools and data tables reward compact rows and visible controls; occasional consumer flows reward more space and guidance. Offer density modes only if users genuinely differ.
- Keep one clear primary action per view or region; demote the rest.

## Interaction states

Every interactive element and data-driven region needs a defined state set. At minimum:

- control states: default, hover (pointer only), focus-visible, active/pressed, selected, disabled, and read-only where applicable;
- async states: loading (skeleton or spinner chosen by expected duration), success, and error with a recovery path;
- data states: empty (first use vs. no results vs. filtered to nothing), partial, overflow (long text, many items), and permission-limited.

Disabled controls should explain why when the reason is not obvious; consider leaving them enabled and validating instead. Loading indicators must not shift layout when content arrives.

## Responsive layouts

Design for the workflow at each size, not only the geometry. Decide what stays primary, what collapses, and which interaction model changes (hover to tap, table to list, side panel to full-screen sheet). Prefer fluid layouts with content-driven breakpoints and container queries for reusable components. Check text enlargement and zoom, not just viewport width. Touch targets need adequate size and spacing.

## Design-to-code fidelity

When implementing from Figma, specs, or screenshots:

1. Map design values to existing tokens; flag values that do not match any token rather than adding magic numbers.
2. Confirm missing information (states, breakpoints, long content, dark theme) instead of guessing silently; make the smallest reversible assumption and list it.
3. Use the real component library; a near-match component restyled locally is preferable to a new lookalike.
4. Compare the rendered result to the source at the same viewport, side by side, and list intentional deviations.

Screenshots lose exact values; state that measurements from screenshots are approximate.

## Component libraries

- Add a component when a pattern repeats with the same behavior, not when two things look similar.
- Define the API around variants and states that the design system names; avoid boolean prop explosions and arbitrary style overrides.
- Document each component with purpose, anatomy, variants, states, content guidelines, and do/don't examples in the project's catalog.
- Version and communicate breaking visual changes; provide a migration note for consumers.
- Code organization and package boundaries belong to `frontend-architecture`.

## UI audit and usability evaluation

For a heuristic audit or lightweight usability evaluation, read [references/ui-audit-checklist.md](references/ui-audit-checklist.md). In short:

1. Define the users, two to five key tasks, and the scope (screens, breakpoints, themes).
2. Walk through each task step by step as the target user, recording where the next action, system status, or outcome is unclear.
3. Evaluate against usability heuristics and the design-system consistency checks in the reference.
4. Rate each finding by severity (impact x frequency x persistence) and give evidence: screen, step, observation.
5. Recommend the smallest coherent fix and group fixes by shared root cause, such as a missing token or primitive.

A heuristic audit is expert judgment, not user research; say so, and recommend testing with real users for high-stakes flows. Route generic-looking or template-derived design critique to `anti-ai-slop` and full accessibility audits to `accessibility`.

## Verification

- Render the changed UI in each supported theme and breakpoint; exercise every defined state with realistic and extreme content.
- Measure contrast for new or changed color pairs.
- Search the diff for raw color, spacing, and font values that bypass tokens.
- Compare against the source design where provided and list deviations.
- Check keyboard focus visibility and text zoom on changed components.
- If rendering or tooling was unavailable, say exactly what was not verified.

## Report

Return:

- the design thesis or problem framing in one or two sentences;
- token, component, and layout changes, separating new additions from modified shared values (with affected consumers);
- deviations from the source design and assumptions made;
- for audits, findings ordered by severity with evidence and recommended fix;
- checks actually run (with results), separated from checks not run or only recommended; never claim a visual check that was not performed.

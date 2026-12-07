# UI Audit Checklist

Read this when performing a heuristic UI audit, a design-system consistency review, or a lightweight usability evaluation. Use it as prompts for evidence gathering, not as a score sheet; skip items that do not apply to the scope.

## Setup

- Users and context: who, how often, on which devices, with what expertise.
- Key tasks: two to five concrete tasks with a clear success outcome (for example, "invite a teammate with editor rights").
- Scope: screens, flows, breakpoints, themes, locales, and states to cover.
- Evidence sources: rendered UI, screenshots, recordings, analytics, support tickets, prior research. Record which were available.

## Task walkthrough

For each task, step through as the target user and answer at every step:

1. Will the user know what to do here to progress toward the goal?
2. Is the control or path for the next action visible and recognizable?
3. Will the user connect that control with what they want to do?
4. After acting, does the interface show that progress was made and what happens next?

Record the step, the observation, and the likely user consequence (error, hesitation, abandonment, wrong outcome).

## Usability heuristics

- **System status**: loading, saving, syncing, and background work are visible; feedback arrives promptly; long operations show progress.
- **Match with the real world**: labels use the users' vocabulary and domain terms, not internal or technical names; order follows the users' mental model.
- **User control and freedom**: undo, cancel, back, and exit are available; destructive actions confirm or are reversible.
- **Consistency and standards**: the same action looks and behaves the same everywhere; platform conventions are respected.
- **Error prevention**: constraints, sensible defaults, and inline validation prevent mistakes before submission.
- **Recognition over recall**: options, recent items, and context are visible rather than memorized across screens.
- **Flexibility and efficiency**: frequent users have shortcuts, bulk actions, and saved preferences without burdening novices.
- **Focused design**: each view shows what the task needs; secondary information is disclosed on demand.
- **Error recovery**: messages say what happened, why, and how to fix it, in plain language, next to the cause.
- **Help**: guidance is contextual and searchable; empty states teach the first step.

## Visual and system consistency

- Hierarchy: one clear primary action per region; heading levels reflect structure; important information is not buried.
- Alignment and grid: consistent edges and content widths; no near-miss alignments.
- Spacing: values come from the scale; related items are closer than unrelated groups.
- Typography: sizes and weights map to named roles; body measure and line height support reading; numerals align in data.
- Color: values come from semantic tokens; meaning is not conveyed by color alone; contrast measured in every theme.
- Components: the same pattern uses the same component; no lookalike duplicates; variants used as documented.
- States: hover, focus-visible, active, selected, disabled, loading, empty, error, and overflow exist and look intentional.
- Responsive: content reprioritizes at narrow widths; nothing clips or disappears; touch targets are usable; zoom and text enlargement do not break layout.
- Content: real lengths, translations, and missing values handled; copy is specific and actionable.

## Severity rating

Rate each finding on:

- impact: how badly it blocks or misleads the user when encountered;
- frequency: how many users or sessions encounter it;
- persistence: whether users learn around it or hit it repeatedly.

Use a simple scale and define it in the report:

- **Critical**: prevents task completion, causes data loss, or misleads about consequential outcomes.
- **Major**: significant delay, frequent errors, or workarounds on a key task.
- **Minor**: friction or inconsistency with a low cost.
- **Cosmetic**: polish with no measurable task effect.

## Finding format

For each finding:

- ID and severity;
- location (screen, step, breakpoint, theme);
- observation (what is visible or what happened);
- heuristic or system rule affected;
- user impact;
- recommended fix (smallest coherent change) and whether it belongs in a shared token or component.

Group findings that share a root cause. End with what was not covered and recommend user testing for high-severity or uncertain findings.

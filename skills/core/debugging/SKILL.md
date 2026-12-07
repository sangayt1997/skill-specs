---
name: debugging
description: Find and fix the root cause of bugs systematically - reproduce, minimize, gather evidence from logs, stack traces, debuggers, git history and bisect, test falsifiable hypotheses one change at a time, fix the cause rather than the symptom, and add a regression test. Use for failing tests, crashes, exceptions, wrong output, flaky or intermittent failures, "it works on my machine", or regressions after a change. Not for coordinating a live production outage (use `incident-response`) or speed tuning (use `frontend-performance` or `query-performance`).
---

# Debugging

Turn "something is wrong" into a confirmed root cause, a minimal fix for that cause, and a test that would have caught it. The output distinguishes the root cause from contributing factors and states exactly how the fix was verified.

Debugging is an experiment loop, not a search for a plausible patch. Every change you make should either gather evidence or test a specific hypothesis.

## Working method

1. **Define the failure precisely.** Expected vs. actual behavior, exact error text, inputs, environment (OS, runtime and dependency versions, config, data), and when it started. Read the full stack trace and the first error, not only the last.
2. **Reproduce it.** Get a reliable reproduction with the narrowest command: a single test, a script, a request. Record the command. If you cannot reproduce, say so and gather more evidence before changing code.
3. **Minimize.** Shrink inputs, data, configuration, and code path until removing anything else makes the failure disappear. A small reproduction often reveals the cause directly and becomes the regression test.
4. **Gather evidence.** Logs, traces, debugger breakpoints, targeted temporary logging, assertions, network and database inspection, `git log`/`git blame` on the failing area, and diffing a working vs. failing environment.
5. **Form falsifiable hypotheses.** Write each as "if X is the cause, then doing Y will show Z". Prefer the hypothesis that is cheapest to test and most likely given the evidence.
6. **Test one change at a time.** Change one variable, observe, and record the result. Revert experiments that did not confirm anything.
7. **Fix the cause.** Make the smallest change that addresses the root cause at the layer that owns the invariant. Then check for the same defect pattern elsewhere in the changed scope.
8. **Prove it.** Add a regression test that fails without the fix and passes with it, rerun the original reproduction, then run the relevant broader suite.
9. **Clean up.** Remove temporary logging, debug flags, and experiment code.

For a live production incident, mitigate first and diagnose afterwards (use `incident-response`).

## Guardrails

- **MUST NOT** declare a bug fixed without rerunning the reproduction and seeing the failure gone; if it could not be reproduced, say the fix is unverified.
- **MUST NOT** suppress the symptom: no swallowing exceptions, empty catch blocks, deleting or skipping the failing test, loosening assertions, or adding `// @ts-ignore`-style escapes to make errors disappear.
- **MUST NOT** hide timing problems with sleeps, longer timeouts, or retries unless the underlying operation is legitimately eventually consistent and you can explain why.
- **MUST NOT** run destructive commands, mutate shared or production data, or attach debuggers to production systems without explicit authorization.
- **MUST NOT** paste secrets, tokens, or personal data from logs into output; redact them.
- **SHOULD** keep the fix scoped to the bug. Record unrelated problems you notice instead of fixing them in the same change.
- **SHOULD** preserve evidence (commands, outputs, commit hashes) so others can follow the reasoning.
- **MAY** add permanent diagnostics (better error messages, structured logs) when the bug was hard to find because context was missing.

## Evidence techniques

- **Stack traces:** find the first frame in project code; check whether the reported line is the cause or where a bad value was finally used. Trace the bad value backward to where it was created.
- **Git history:** `git log -p -- <path>`, `git blame`, and recent dependency or lockfile changes. For regressions with a known good revision, use `git bisect` with a scripted test (`git bisect run <cmd>`). Bisect locally only; it does not change shared state, but finish with `git bisect reset`.
- **Differential debugging:** compare working vs. failing environment, input, version, or configuration and narrow the difference by halves.
- **Instrumentation:** add temporary logs with distinctive prefixes at boundaries (inputs, outputs, branch decisions), or use a debugger with conditional breakpoints. Prefer one well-placed probe over dozens.
- **Assertions:** assert the invariant you believe holds; the first assertion that fails localizes the bug.
- **Dependencies:** check installed versions against the lockfile and the version-matched changelog or issue tracker before assuming a library bug. Verify a suspected library bug with a minimal standalone reproduction.

## Intermittent and environment-specific bugs

- Run the failing test many times in a loop, with randomized order and parallelism, to measure the failure rate before and after the fix.
- Suspect shared state, test order dependence, time zones and clocks, randomness without seeds, uninitialized data, caches, concurrency and ordering, resource limits, and network variance.
- For races, identify the two operations and the interleaving that breaks the invariant; fix with proper synchronization, ordering, idempotency, or awaiting the actual condition (use `concurrency`).
- "Works on my machine": diff versions, environment variables, config files, file system case sensitivity, locale, and data between environments.

## Root cause vs. contributing factors

The root cause is the defect whose correction prevents the failure for this class of inputs. Contributing factors made it possible, worse, or harder to detect: missing validation, missing test coverage, misleading names, poor error messages, absent monitoring. Report both, fix the root cause, and recommend (not silently implement) fixes for contributing factors unless they are trivial and in scope.

Ask "why" until the answer is a change you can make in code, config, or data. Stop when further "whys" leave the codebase (for example, a process or organizational issue) and note them as contributing factors.

## Anti-patterns

- Shotgun debugging: changing several things at once, then not knowing which one mattered.
- Fixing where the error surfaced instead of where the bad state originated.
- Adding null checks or default values that mask an upstream contract violation.
- Retrying, sleeping, or increasing timeouts to make a race less likely.
- Catching and logging an exception, then continuing in an invalid state.
- Reverting or upgrading dependencies at random without a hypothesis.
- Trusting a hypothesis because it is plausible, without an experiment that could have disproven it.
- Declaring success because the test passed once when the failure was intermittent.

## Verification

- The original reproduction now passes; for intermittent failures, a loop of N runs passes where it previously failed at a measured rate.
- The regression test fails on the pre-fix code and passes after (state whether you actually ran it against the pre-fix code).
- The relevant test suite, type checker, and linter pass, or failures are shown to be pre-existing.
- Temporary instrumentation has been removed.

## Report

```text
Symptom:        <what was observed, with error text>
Reproduction:   <command / steps>
Root cause:     <defect, file:line, and why it produces the symptom>
Contributing:   <factors that allowed or hid it>
Fix:            <what changed and why it addresses the cause>
Verification:   Ran: <commands and results>. Not run: <what and why>
Follow-ups:     <recommended, out of scope>
```

If the cause is not yet confirmed, report the leading hypotheses, the evidence for and against each, and the next experiment - not a speculative fix presented as final.

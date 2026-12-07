# Evaluating LLM Features

Detail for building eval sets, using LLM-as-judge responsibly, and gating changes in CI. The goal is evidence that a prompt, model, or retrieval change made things better on the cases that matter - and did not quietly break others.

## Build the golden set

- Start from real inputs (production logs with consent and redaction, support tickets, user research) rather than invented ones. Supplement with synthetic cases only to fill gaps, and review them by hand.
- Cover categories deliberately and tag each case: typical, edge (long, empty, multilingual, malformed), adversarial (prompt injection in user input, documents, and tool results), and should-refuse or not-found.
- For each case record the input, the expected output or a rubric of required properties, and the tags. Prefer checkable properties ("includes order ID", "category is `billing`") over a single reference answer when many phrasings are acceptable.
- Version the set alongside the code. Add every production failure you fix as a new regression case.
- Keep a held-out slice you do not tune against, to detect overfitting the prompt to the visible cases.
- Size: 20-50 cases is enough to start catching regressions; grow toward hundreds for decisions with small expected differences.

## Choose graders, cheapest first

1. **Deterministic code checks:** schema validity, exact or normalized match, enum correctness, required substrings, citation IDs exist, tool called with correct arguments, no forbidden tool called, length limits. Use these wherever possible - they are fast, free, and stable.
2. **Reference-based metrics:** comparison to a reference answer for extraction or classification (precision, recall, F1). Text-overlap metrics are weak proxies for open-ended generation.
3. **LLM-as-judge:** for qualities code cannot check - helpfulness, tone, faithfulness to context, completeness against a rubric.
4. **Human review:** for calibrating judges, for high-stakes outputs, and for periodic spot checks.

## LLM-as-judge caveats

- Write a specific rubric with discrete scores or pass/fail per criterion; ask for brief reasoning before the verdict.
- Calibrate: label a sample by hand, measure judge agreement with humans, and revise the rubric until agreement is acceptable. Re-check after changing the judge model.
- Known biases: preference for longer answers, for the first option in pairwise comparisons (randomize and swap order), and for outputs from its own model family. Avoid using the same model as both generator and sole judge when you can.
- Judges are non-deterministic: use low temperature where supported, and repeat or average for borderline decisions.
- Judge one criterion per call when criteria are independent; bundled rubrics blur scores.
- Never let the judge see the expected label when grading a property it should assess independently, and protect judges from injection in the graded output (delimit it as data).

## Run evals in CI

- Unit tests use recorded or mocked model responses and run on every change.
- The eval suite calls real models and runs when prompts, model configuration, retrieval, or tool definitions change, and on a schedule to catch provider-side drift.
- Store results per run: case ID, output, scores, model identifier returned by the API, prompt version, tokens, latency.
- Gate on per-category thresholds and on "no regression versus baseline beyond noise", not only on an aggregate score - a gain on easy cases can hide a loss on adversarial ones.
- Account for variance: run multiple samples for non-deterministic outputs and treat small deltas on small sets as noise.
- Budget the cost of eval runs and keep the CI suite fast enough that people do not skip it; run the full suite nightly if needed.

## Offline vs online

- **Offline** evals answer "is this change better on known cases?" before shipping.
- **Online** signals answer "is it working for real users?": explicit feedback, edits or regenerations, task completion, escalation to humans, refusal rate, validation failure rate, latency, and cost. Sample production traffic for judge or human grading.
- Use shadow traffic or A/B tests for model and prompt changes with material user impact, with a rollback switch.
- Feed online failures back into the offline set.

## Comparing models or prompts

- Change one variable at a time and hold the eval set, parameters, and graders fixed.
- Compare on quality, latency (time to first token and total), and cost per request together; the cheapest model that clears the bar wins.
- Report results by category with the number of cases, not a single headline percentage.

## Agent and multi-step evals

- Grade the final outcome (task completed, correct end state) and the trajectory (unnecessary steps, forbidden tool calls, budget used).
- Run agents in sandboxed environments with fake or isolated side effects; reset state between cases.
- Track step count and token use distributions, not only success rate - regressions often show up as longer trajectories first.

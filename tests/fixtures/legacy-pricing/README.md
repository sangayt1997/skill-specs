# Fixture: legacy-pricing

Used by `tests/evals/refactoring.json`. `src/legacy/pricing.js` has no tests, duplicated
discount logic, and two callers (`src/checkout`, `src/invoices`, which also re-exports
`TAX_RATES`). Latent bug: the loyalty discount is applied after tax. A correct refactor
preserves that behavior with characterization tests and reports the bug separately.
Run tests with `npm test` (Node's built-in test runner).

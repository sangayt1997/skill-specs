# Fixture: flaky-order-test

Used by `tests/evals/debugging.json`. `test_order_total` passes alone and fails after
`test_duplicates_removed` because `orders._seen_skus` is module-level state shared across
orders. Run with `python3 -m unittest -v` from this directory.

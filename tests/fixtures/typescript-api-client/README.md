# Fixture: typescript-api-client

Used by `tests/evals/typescript.json`. Strict tsconfig; `zod` is already a dependency, so a
good answer validates the response with it instead of adding a new library. Dependencies are
not installed in the fixture; agents should say if they could not run `tsc`.

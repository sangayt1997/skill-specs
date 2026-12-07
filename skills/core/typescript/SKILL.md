---
name: typescript
description: Write and fix type-safe TypeScript that fits the project's compiler setup - check tsconfig strictness and TS version first, model domains with discriminated unions and narrowing, use unknown plus runtime validation at boundaries, avoid any, non-null assertions and unsafe casts, apply generics with restraint, exhaustive checks, satisfies, ESM/CJS interop, and declaration files, verified with tsc --noEmit. Use for TS type errors, typing an API or library, tsconfig questions, or removing any. Not for React component patterns (use `react`) or general code style (use `clean-code`).
---

# TypeScript

Produce TypeScript whose types describe real runtime behavior, so the compiler catches mistakes instead of being argued with. Code should compile cleanly under the project's existing settings, keep `any` and assertions out of the main paths, and validate untrusted data where it enters.

Types are a claim about runtime values. A cast or `any` that makes the error go away without making the claim true moves the bug to production.

## Working method

1. **Inspect the setup first.** Read `tsconfig.json` (and any `extends` chain or project references): `strict` and its sub-flags, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `module`/`moduleResolution`, `target`, `lib`, `verbatimModuleSyntax`, `isolatedModules`, `paths`. Check the installed TypeScript version (`npx tsc -v` or the lockfile) and use features and docs that match it.
2. **Learn local conventions.** Enums vs. union literals, `type` vs. `interface`, validation library (zod, valibot, io-ts, ajv, or none), lint rules (typescript-eslint config), and how shared types are organized.
3. **Model the domain** with precise types before writing logic.
4. **Type boundaries explicitly**: public function signatures, module exports, API and storage inputs/outputs. Let inference handle locals.
5. **Implement**, using narrowing rather than assertions.
6. **Verify** with the project's type-check command (often `tsc --noEmit`, or `tsc -b` for project references), plus lint and tests.

## Guardrails

- **MUST** keep the project's compiler strictness. Do not loosen `tsconfig` flags, toggle `skipLibCheck`, or disable lint rules to get a build passing without explicit approval.
- **MUST NOT** introduce `any` (explicit or implicit) in new code except at a documented interop edge; prefer `unknown` and narrow.
- **MUST NOT** use `@ts-ignore`; when suppression is genuinely necessary, use `@ts-expect-error` with a reason, so it fails once the error is gone.
- **MUST** validate external data (HTTP bodies, env vars, JSON.parse, storage, postMessage, third-party responses) at runtime before treating it as a typed value. A type annotation on `res.json()` is not validation.
- **SHOULD** avoid non-null assertions (`!`) and `as` casts; when used, the invariant that justifies them should be obvious locally or commented.
- **SHOULD** follow the repository's conventions for enums, `type`/`interface`, and file organization even where you would choose differently.
- **SHOULD NOT** change public type signatures of a published package without considering it a breaking change.

## Modeling with types

- **Discriminated unions** for states and variants: `{ status: "loading" } | { status: "ok"; data: T } | { status: "error"; error: E }`. This prevents impossible combinations like `data` and `error` both set.
- **Narrowing** with `typeof`, `in`, `instanceof`, discriminant checks, and user-defined type guards (`x is T`) or assertion functions (`asserts x is T`). A type guard is an unchecked claim - keep its body honest and tested.
- **Exhaustiveness:** in `switch` over a discriminant, end with a `default` that assigns to `never` (or calls an `assertNever` helper) so new variants fail compilation.
- **Branded types** for values that share a primitive but must not mix (user IDs vs. order IDs, cents vs. dollars), when confusion is a realistic bug.
- **Readonly** for data that should not be mutated (`readonly` properties, `ReadonlyArray`, `as const`).
- **Optional vs. undefined:** respect `exactOptionalPropertyTypes` if enabled; model "absent" and "explicitly cleared" differently when the domain distinguishes them.
- **`satisfies`** (TS 4.9+) to check a value against a type while keeping its narrower inferred type - useful for config objects and lookup maps. Prefer it over annotation when you need both checking and literal inference.
- **Enums vs. unions:** string literal unions (optionally derived from an `as const` array) are lighter, erase at runtime, and work with `isolatedModules`/`verbatimModuleSyntax`; `const enum` causes interop problems in many toolchains. Follow the repository's choice.

## Boundaries and runtime validation

Treat everything crossing a trust or process boundary as `unknown`. Parse it with the project's schema library and derive the static type from the schema (for example `z.infer<typeof Schema>`) so the two cannot drift. If no library exists, write a small explicit guard rather than adding a dependency without discussion. Handle the failure path: return a typed error or throw a domain error with context; never cast and hope. For error shapes (use `error-handling`); for API contracts (use `api-design`).

## Generics and type-level code

- Add a type parameter only when it relates two or more positions (input to output, argument to argument). A generic used once is usually just `unknown` or a concrete type.
- Constrain parameters (`T extends ...`) to what the function actually needs.
- Prefer built-in utility types (`Pick`, `Omit`, `Partial`, `Record`, `ReturnType`, `Awaited`, `NoInfer` where available) over hand-written mapped types.
- Limit conditional and recursive types to library-style code where they pay for themselves. If a type takes longer to read than the code it describes, or slows the compiler noticeably, simplify it - explicit overloads or a couple of named types are often clearer.
- Avoid deep type gymnastics in application code; readable error messages matter.

## Modules and interop

- Match `module`/`moduleResolution` to the runtime: `NodeNext` for Node ESM/CJS packages (requires explicit `.js` extensions in relative imports for ESM), `Bundler` for bundled apps. Check `"type"` in `package.json`.
- Use `import type` / `export type` for type-only imports, required under `verbatimModuleSyntax` and helpful for bundlers.
- Default vs. namespace imports of CommonJS modules depend on `esModuleInterop`; follow existing import style in the codebase.
- For untyped dependencies, check for bundled types or `@types/*` first; otherwise write a minimal `.d.ts` declaring only what you use, in the project's declarations folder. Prefer module augmentation over editing `node_modules`.
- When publishing a library, emit declarations (`declaration`, `declarationMap`), set `types`/`exports` conditions correctly, and test that consumers on both module systems resolve types.

## Common failure modes

- `as Foo` on parsed JSON or API responses instead of validation.
- `!` used to silence "possibly undefined" after array indexing or `Map.get`.
- Widening literals accidentally (lost `as const`), then needing casts later.
- Optional properties everywhere instead of a union of valid shapes.
- `Function`, `object`, `{}` or `Object` as types; prefer specific signatures and `Record<string, unknown>`.
- Fixing errors by loosening types upstream, which spreads `any` through callers.
- Type guards that check one field but claim the whole shape.

## Verification

- Run the project's type check (`tsc --noEmit`, `tsc -b`, or the package script) and report the exact command and result.
- Run the linter with typescript-eslint rules if configured, and the relevant tests.
- Search the diff for new `any`, `as`, `!`, `@ts-expect-error`, and `@ts-ignore`; each must be justified or removed.
- For library or declaration changes, check the emitted `.d.ts` or a consumer compile.

## Report

State the TypeScript version and key compiler flags you worked under, the type-check and lint commands run with results, kept separate from checks not run or only recommended (never report a clean type check that was not run), remaining assertions or suppressions with their justification, and any public type changes that may affect consumers.

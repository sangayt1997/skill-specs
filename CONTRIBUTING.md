# Contributing

Contributions to `skill-specs` are welcome.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Before You Start

- Search existing skills, issues, and pull requests for related work.
- Open a skill proposal before implementing a new skill, new category, overlapping scope, or material format change.
- Use GitHub Discussions for exploratory questions that are not ready to become actionable issues.

Small corrections and focused improvements may go directly to a pull request.

## Development Workflow

1. Fork the repository and create a branch from the latest `main`.
2. Use a descriptive branch name such as `skill/caching`, `docs/authoring`, or `fix/validation`.
3. Make one focused change and update related documentation.
4. Run `bash scripts/validate-skills.sh` and `python3 scripts/eval_routing.py`.
5. Review the complete diff for unrelated changes.
6. Open a pull request and complete the pull-request template.

Write clear commit messages that explain the change. Maintainers may squash commits when merging.

## Adding or Updating a Skill

The [skill authoring guide](docs/skill-authoring-guide.md) is the normative standard; its section 8 is the full checklist. In short:

- Put a skill at `skills/<category>/<skill-name>/SKILL.md`, with the directory matching the YAML `name`. Propose new categories before creating them.
- Start from [`templates/skill/SKILL.md`](templates/skill/SKILL.md). Use only `name` and `description` frontmatter; end the description with `Not for … (use other-skill)` boundaries.
- Keep `SKILL.md` under 500 lines. Optional `references/`, `assets/`, or `scripts/` are allowed only when linked from `SKILL.md`.
- Add `tests/evals/<skill-name>.json` with trigger prompts, near-misses, and at least one scenario ([evaluation](docs/evaluation.md)).
- Update `README.md`, regenerate the catalog and marketplace, and record material sources in [research references](docs/research-references.md).
- Write original text; follow [attributions](docs/attributions.md) before using any third-party material.

Run before opening a pull request:

```bash
python3 scripts/build_marketplace.py && python3 scripts/build_catalog.py
bash scripts/validate-skills.sh
python3 scripts/eval_routing.py --verbose
```

## Pull-Request Expectations

A pull request should:

- explain the problem and rationale;
- link the relevant issue or proposal when applicable;
- remain focused enough to review confidently;
- preserve existing behavior outside its stated scope;
- include evidence or realistic examples for non-obvious rules; and
- pass required automated checks and Code Owner review.

Review comments are part of collaborative quality control. Resolve conversations only after addressing the feedback or documenting the agreed outcome.

AI-assisted contributions are welcome, but the contributor remains responsible for every submitted line. Disclose material AI assistance in the pull request and verify accuracy, licensing, safety, and consistency yourself.

## Licensing

By submitting a contribution, you agree that it may be distributed under this repository's [MIT License](LICENSE). Only submit material you have the right to license.

## Security

Do not open public issues for vulnerabilities, exposed secrets, or unsafe instructions with security impact. Follow [SECURITY.md](SECURITY.md).

#!/usr/bin/env python3
"""Validate the skill-specs repository.

Standard library only. Checks are deterministic and structural; they do not
judge whether guidance is good. See docs/evaluation.md for behavioral evals.

Usage: python3 scripts/validate_skills.py [--quiet]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
EVALS_DIR = ROOT / "tests" / "evals"

# Agent Skills specification (https://agentskills.io/specification)
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NAME_MAX = 64
DESCRIPTION_MAX = 1024
COMPATIBILITY_MAX = 500
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}

# Repository policy (docs/skill-authoring-guide.md)
DESCRIPTION_MIN = 80
SKILL_MAX_LINES = 500
ALLOWED_SKILL_ENTRIES = {"SKILL.md", "references", "scripts", "assets"}
BODY_TOKEN_BUDGET = 5000  # spec recommendation for the activated body
CHARS_PER_TOKEN = 4  # conservative estimate for English Markdown
PLACEHOLDER_SKILLS = {"other-skill", "skill-name", "x"}
KNOWN_SKILLS = {p.parent.name for p in SKILLS_DIR.glob("*/*/SKILL.md")}
MIN_SHOULD_TRIGGER = 3
MIN_SHOULD_NOT_TRIGGER = 3

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "LICENSE",
    "SECURITY.md",
    "docs/skill-catalog.md",
    "docs/research.md",
    "docs/research-references.md",
    "templates/skill/SKILL.md",
    ".claude-plugin/marketplace.json",
]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")

errors: list[str] = []


def error(message: str) -> None:
    errors.append(message)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]] | None:
    """Parse the minimal YAML subset used by SKILL.md frontmatter.

    Supports `key: value`, folded/literal block scalars (`>`, `|`), and a
    one-level nested mapping (for `metadata`). Returns (fields, body_lines).
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        error(f"{rel(path)}: must start with YAML frontmatter '---'")
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        error(f"{rel(path)}: missing closing frontmatter delimiter")
        return None

    fields: dict[str, str] = {}
    i = 1
    while i < end:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        match = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
        if not match:
            error(f"{rel(path)}:{i + 1}: unparseable frontmatter line: {line!r}")
            i += 1
            continue
        key, value = match.group(1), match.group(2).strip()
        if key in fields:
            error(f"{rel(path)}: duplicate frontmatter key '{key}'")
        i += 1
        if value in {">", "|", ">-", "|-", ""}:
            block: list[str] = []
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            joiner = "\n" if value.startswith("|") else " "
            value = joiner.join(part for part in block if part).strip()
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[key] = value
    return fields, lines[end + 1 :]


def check_links(path: Path, body: list[str]) -> None:
    for number, line in enumerate(body, start=1):
        for target in LINK_RE.findall(line):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not (path.parent / file_part).resolve().exists():
                error(f"{rel(path)}: broken relative link '{target}'")


def check_readiness(skill_md: Path, body: list[str]) -> None:
    """Production-readiness contract (docs/skill-authoring-guide.md section 5a)."""
    text = "\n".join(body)
    headings = [line[3:].strip() for line in body if line.startswith("## ")]
    if len(text) / CHARS_PER_TOKEN > BODY_TOKEN_BUDGET:
        error(f"{rel(skill_md)}: body is ~{int(len(text) / CHARS_PER_TOKEN)} tokens "
              f"(budget {BODY_TOKEN_BUDGET}); move mode-specific detail into references/")
    for required in ("Guardrails", "Verification"):
        if not any(required.lower() in h.lower() for h in headings):
            error(f"{rel(skill_md)}: needs a '## ...{required}...' section")
    if not headings or "report" not in headings[-1].lower():
        error(f"{rel(skill_md)}: the last '##' section must be the Report section")
    else:
        report = text[text.rfind("\n## " + headings[-1]):]
        if "not run" not in report.lower():
            error(f"{rel(skill_md)}: Report must tell the agent to separate checks run from checks "
                  "not run (include the words 'not run')")
    for target in re.findall(r"\((?:use|see) `([a-z0-9][a-z0-9-]*)`", text):
        if target not in KNOWN_SKILLS | PLACEHOLDER_SKILLS:
            error(f"{rel(skill_md)}: refers to unknown skill `{target}`")


def validate_skill(skill_md: Path) -> str | None:
    parsed = parse_frontmatter(skill_md)
    if parsed is None:
        return None
    fields, body = parsed
    directory = skill_md.parent
    name = fields.get("name", "")
    description = fields.get("description", "")

    if not NAME_RE.match(name):
        error(f"{rel(skill_md)}: name '{name}' must be lowercase kebab-case")
    if len(name) > NAME_MAX:
        error(f"{rel(skill_md)}: name exceeds {NAME_MAX} characters")
    if name != directory.name:
        error(f"{rel(skill_md)}: name '{name}' does not match directory '{directory.name}'")

    if not description:
        error(f"{rel(skill_md)}: description is required")
    elif len(description) > DESCRIPTION_MAX:
        error(f"{rel(skill_md)}: description is {len(description)} chars (max {DESCRIPTION_MAX})")
    elif len(description) < DESCRIPTION_MIN:
        error(f"{rel(skill_md)}: description is too short to support reliable activation")
    if description and not re.search(r"\b(Use|Apply)\b", description):
        error(f"{rel(skill_md)}: description should state when to use the skill ('Use when/for ...')")
    if "<" in description or ">" in description:
        error(f"{rel(skill_md)}: description must not contain angle brackets")

    unknown = set(fields) - SPEC_FIELDS
    if unknown:
        error(f"{rel(skill_md)}: non-portable frontmatter fields {sorted(unknown)}; "
              "keep platform extensions out of SKILL.md (see docs/compatibility.md)")
    if len(fields.get("compatibility", "")) > COMPATIBILITY_MAX:
        error(f"{rel(skill_md)}: compatibility exceeds {COMPATIBILITY_MAX} characters")

    total_lines = len(body) + len(fields) + 2
    if total_lines > SKILL_MAX_LINES:
        error(f"{rel(skill_md)}: {total_lines} lines; keep SKILL.md under {SKILL_MAX_LINES} "
              "and move detail into references/")

    if not any(line.startswith("# ") for line in body):
        error(f"{rel(skill_md)}: body needs a top-level '# ' heading")

    check_readiness(skill_md, body)

    for entry in directory.iterdir():
        if entry.name not in ALLOWED_SKILL_ENTRIES:
            error(f"{rel(entry)}: unexpected entry; skill directories may contain only "
                  f"{sorted(ALLOWED_SKILL_ENTRIES)}")
        elif entry.name != "SKILL.md" and not entry.is_dir():
            error(f"{rel(entry)}: must be a directory")
        elif entry.is_dir() and not any(entry.iterdir()):
            error(f"{rel(entry)}: empty directory")

    # Every bundled resource must be reachable from SKILL.md, otherwise agents never load it.
    text = skill_md.read_text(encoding="utf-8")
    for resource in directory.rglob("*"):
        if resource.is_file() and resource != skill_md:
            if resource.relative_to(directory).as_posix() not in text:
                error(f"{rel(resource)}: not referenced from SKILL.md (unreachable resource)")

    check_links(skill_md, body)
    for reference in directory.glob("references/**/*.md"):
        check_links(reference, reference.read_text(encoding="utf-8").splitlines())
    return name


def validate_evals(skill_names: set[str]) -> None:
    if not EVALS_DIR.is_dir():
        error("tests/evals/ is missing")
        return
    seen: set[str] = set()
    for path in sorted(EVALS_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            error(f"{rel(path)}: invalid JSON: {exc}")
            continue
        skill = data.get("skill")
        if path.stem != skill:
            error(f"{rel(path)}: 'skill' must equal the file name")
        if skill not in skill_names:
            error(f"{rel(path)}: no skill named '{skill}'")
        seen.add(skill)
        should = data.get("should_trigger", [])
        should_not = data.get("should_not_trigger", [])
        if len(should) < MIN_SHOULD_TRIGGER:
            error(f"{rel(path)}: needs at least {MIN_SHOULD_TRIGGER} should_trigger prompts")
        if len(should_not) < MIN_SHOULD_NOT_TRIGGER:
            error(f"{rel(path)}: needs at least {MIN_SHOULD_NOT_TRIGGER} should_not_trigger prompts")
        for item in should_not:
            if not isinstance(item, dict) or "prompt" not in item:
                error(f"{rel(path)}: should_not_trigger entries need 'prompt' (and optional 'better_skill')")
            elif item.get("better_skill") and item["better_skill"] not in skill_names:
                error(f"{rel(path)}: better_skill '{item['better_skill']}' does not exist")
        for scenario in data.get("scenarios", []):
            if not scenario.get("prompt") or not scenario.get("expectations"):
                error(f"{rel(path)}: each scenario needs 'prompt' and non-empty 'expectations'")
            fixture = scenario.get("fixture")
            if fixture and not (ROOT / fixture).is_dir():
                error(f"{rel(path)}: fixture directory '{fixture}' does not exist")
    for missing in sorted(skill_names - seen):
        error(f"tests/evals/{missing}.json: missing eval file for skill '{missing}'")


def validate_catalog(skill_paths: dict[str, Path]) -> None:
    for doc in ("README.md", "docs/skill-catalog.md", "docs/research-references.md"):
        if not (ROOT / doc).is_file():
            continue  # reported as a missing required file
        text = (ROOT / doc).read_text(encoding="utf-8")
        for name in skill_paths:
            if f"`{name}`" not in text:
                error(f"{doc}: skill '{name}' is not listed")
    if not (ROOT / "docs/skill-catalog.md").is_file():
        return
    catalog = (ROOT / "docs/skill-catalog.md").read_text(encoding="utf-8")
    for match in re.findall(r"\((\.\./skills/[^)]+/SKILL\.md)\)", catalog):
        if not (ROOT / "docs" / match).resolve().exists():
            error(f"docs/skill-catalog.md: stale link {match}")


def validate_marketplace(skill_paths: dict[str, Path]) -> None:
    path = ROOT / ".claude-plugin" / "marketplace.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        error(f".claude-plugin/marketplace.json: {exc}")
        return
    listed: list[str] = []
    for plugin in data.get("plugins", []):
        for skill in plugin.get("skills", []):
            target = (ROOT / skill).resolve()
            if not (target / "SKILL.md").is_file():
                error(f"marketplace.json: plugin '{plugin.get('name')}' lists missing skill path {skill}")
            listed.append(target.name)
    duplicates = {name for name in listed if listed.count(name) > 1}
    if duplicates:
        error(f"marketplace.json: skills listed in more than one plugin: {sorted(duplicates)}")
    for name in sorted(set(skill_paths) - set(listed)):
        error(f"marketplace.json: skill '{name}' is not included in any plugin")


def validate_repository_text() -> None:
    for file in REQUIRED_FILES:
        path = ROOT / file
        if not path.is_file() or path.stat().st_size == 0:
            error(f"required file is missing or empty: {file}")
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix not in {".md", ".json", ".yml", ".yaml", ".py", ".sh", ".txt"}:
            continue
        if path.stat().st_size == 0:
            error(f"{rel(path)}: empty file")
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if line != line.rstrip():
                error(f"{rel(path)}:{number}: trailing whitespace")
    for doc in list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")):
        check_links(doc, doc.read_text(encoding="utf-8").splitlines())


def main() -> int:
    quiet = "--quiet" in sys.argv
    skill_paths: dict[str, Path] = {}
    skill_files = sorted(SKILLS_DIR.glob("*/*/SKILL.md"))
    if not skill_files:
        error("no skills found under skills/<category>/<skill>/SKILL.md")
    for stray in SKILLS_DIR.glob("*/SKILL.md"):
        error(f"{rel(stray)}: skills must live at skills/<category>/<skill>/SKILL.md")
    for skill_dir in sorted(p for p in SKILLS_DIR.glob("*/*") if p.is_dir()):
        if not (skill_dir / "SKILL.md").is_file():
            error(f"{rel(skill_dir)}: missing SKILL.md")
    for skill_md in skill_files:
        name = validate_skill(skill_md)
        if name:
            if name in skill_paths:
                error(f"duplicate skill name '{name}'")
            skill_paths[name] = skill_md

    template = ROOT / "templates" / "skill" / "SKILL.md"
    if template.is_file():
        parse_frontmatter(template)

    validate_repository_text()
    validate_catalog(skill_paths)
    validate_marketplace(skill_paths)
    validate_evals(set(skill_paths))

    if errors:
        for message in errors:
            print(f"ERROR: {message}", file=sys.stderr)
        print(f"\nValidation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    if not quiet:
        print(f"Validation passed for {len(skill_paths)} skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

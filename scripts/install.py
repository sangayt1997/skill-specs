#!/usr/bin/env python3
"""Install, update, or remove skill-specs skills in any agent's skills directory.

Standard library only. Never overwrites a skill you have edited: each install
records content hashes in <dest>/.skill-specs.json, and updates or removals of
a locally modified skill are refused unless --force is given.

Examples:
  python3 scripts/install.py --list
  python3 scripts/install.py --dest .agents/skills --skill debugging --skill code-review
  python3 scripts/install.py --dest ~/.claude/skills --category core --category quality
  python3 scripts/install.py --dest .agents/skills --all --dry-run
  python3 scripts/install.py --dest .agents/skills --update
  python3 scripts/install.py --dest .agents/skills --remove debugging

Common destinations:
  .agents/skills      Codex, Gemini CLI, Cursor, GitHub Copilot (project)
  ~/.agents/skills    Codex, Gemini CLI, Cursor, GitHub Copilot (user)
  .claude/skills      Claude Code (project)
  ~/.claude/skills    Claude Code (user)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ".skill-specs.json"


def available() -> dict[str, Path]:
    return {p.parent.name: p.parent for p in sorted((ROOT / "skills").glob("*/*/SKILL.md"))}


def tree_hash(directory: Path) -> str:
    digest = hashlib.sha256()
    for file in sorted(p for p in directory.rglob("*") if p.is_file()):
        digest.update(file.relative_to(directory).as_posix().encode())
        digest.update(file.read_bytes())
    return digest.hexdigest()


def load_manifest(dest: Path) -> dict:
    path = dest / MANIFEST
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"source": "https://github.com/sangayt1997/skill-specs", "skills": {}}


def save_manifest(dest: Path, manifest: dict, dry_run: bool) -> None:
    if not dry_run:
        (dest / MANIFEST).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def locally_modified(target: Path, record: dict | None) -> bool:
    return record is None or tree_hash(target) != record["hash"]


def install(name: str, source: Path, dest: Path, manifest: dict, args: argparse.Namespace) -> bool:
    target = dest / name
    record = manifest["skills"].get(name)
    if target.exists():
        if tree_hash(target) == tree_hash(source):
            print(f"  up to date  {name}")
            return True
        if locally_modified(target, record) and not args.force:
            reason = "not installed by this tool" if record is None else "modified locally"
            print(f"  SKIPPED     {name}: {reason}; re-run with --force to overwrite", file=sys.stderr)
            return False
        action = "update"
    else:
        action = "install"
    print(f"  {action:<11} {name} -> {target}")
    if not args.dry_run:
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
        manifest["skills"][name] = {"hash": tree_hash(target), "category": source.parent.name}
    return True


def remove(name: str, dest: Path, manifest: dict, args: argparse.Namespace) -> bool:
    target = dest / name
    record = manifest["skills"].get(name)
    if record is None:
        print(f"  SKIPPED     {name}: not installed by this tool", file=sys.stderr)
        return False
    if target.exists() and locally_modified(target, record) and not args.force:
        print(f"  SKIPPED     {name}: modified locally; re-run with --force to remove", file=sys.stderr)
        return False
    print(f"  remove      {name}")
    if not args.dry_run:
        if target.exists():
            shutil.rmtree(target)
        del manifest["skills"][name]
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dest", help="target skills directory")
    parser.add_argument("--skill", action="append", default=[], help="skill name (repeatable)")
    parser.add_argument("--category", action="append", default=[], help="category name (repeatable)")
    parser.add_argument("--all", action="store_true", help="install every skill")
    parser.add_argument("--update", action="store_true", help="update every skill previously installed here")
    parser.add_argument("--remove", nargs="+", metavar="SKILL", help="remove installed skills")
    parser.add_argument("--list", action="store_true", help="list available skills")
    parser.add_argument("--force", action="store_true", help="overwrite or remove locally modified skills")
    parser.add_argument("--dry-run", action="store_true", help="show what would change")
    args = parser.parse_args()

    skills = available()
    if args.list:
        for name, path in skills.items():
            print(f"{path.parent.name:<13} {name}")
        return 0
    if not args.dest:
        parser.error("--dest is required (see examples above)")

    dest = Path(args.dest).expanduser()
    manifest = load_manifest(dest)
    ok = True

    if args.remove:
        for name in args.remove:
            ok &= remove(name, dest, manifest, args)
        save_manifest(dest, manifest, args.dry_run)
        return 0 if ok else 1

    selected: list[str] = []
    if args.all:
        selected = list(skills)
    if args.update:
        selected += list(manifest["skills"])
    for category in args.category:
        matches = [n for n, p in skills.items() if p.parent.name == category]
        if not matches:
            parser.error(f"unknown category '{category}'")
        selected += matches
    for name in args.skill:
        if name not in skills:
            parser.error(f"unknown skill '{name}' (use --list)")
        selected.append(name)
    if not selected:
        parser.error("choose --skill, --category, --all, --update, or --remove")

    if not args.dry_run:
        dest.mkdir(parents=True, exist_ok=True)
    for name in dict.fromkeys(selected):
        if name not in skills:
            print(f"  SKIPPED     {name}: no longer in this repository (see docs/migration-guide.md)", file=sys.stderr)
            ok = False
            continue
        ok &= install(name, skills[name], dest, manifest, args)
    save_manifest(dest, manifest, args.dry_run)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

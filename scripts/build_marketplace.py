#!/usr/bin/env python3
"""Generate .claude-plugin/marketplace.json from skills/<category>/<skill>/.

One Claude Code plugin per category, so users load only the domains they need.
Run after adding, moving, or removing a skill:

  python3 scripts/build_marketplace.py          # write the file
  python3 scripts/build_marketplace.py --check  # exit 1 if the file is stale
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / ".claude-plugin" / "marketplace.json"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()

CATEGORY_DESCRIPTIONS = {
    "planning": "Requirements analysis and implementation planning.",
    "core": "Cross-cutting engineering: code review, debugging, refactoring, clean code, errors, docs, git, TypeScript.",
    "architecture": "System design, modular design, scalability, and distributed systems.",
    "frontend": "Web frontend: React, Next.js, state, performance, accessibility, i18n, SEO, architecture.",
    "design": "UI/UX design engineering and anti-generic interface critique.",
    "mobile": "React Native and Expo mobile development.",
    "backend": "APIs, authentication, authorization, caching, concurrency, and backend architecture.",
    "database": "Schema design, SQL, migrations, and query and index performance.",
    "quality": "Testing strategy plus unit, integration, and end-to-end testing.",
    "security": "Threat modeling, secure coding, API security, and supply-chain security.",
    "devops": "CI/CD, deployment, Docker, infrastructure as code, observability, and incident response.",
    "ai": "LLM application engineering, agent skill authoring, and MCP server development.",
}
ORDER = list(CATEGORY_DESCRIPTIONS)


def build() -> dict:
    plugins = []
    categories = sorted((p for p in (ROOT / "skills").iterdir() if p.is_dir()),
                        key=lambda p: (ORDER.index(p.name) if p.name in ORDER else len(ORDER), p.name))
    for category in categories:
        skills = sorted(f"./skills/{category.name}/{d.name}" for d in category.iterdir() if (d / "SKILL.md").is_file())
        if not skills:
            continue
        plugins.append({
            "name": f"skill-specs-{category.name}",
            "description": CATEGORY_DESCRIPTIONS.get(category.name, f"{category.name} skills."),
            "version": VERSION,
            "source": "./",
            "strict": False,
            "category": category.name,
            "skills": skills,
        })
    return {
        "name": "skill-specs",
        "owner": {"name": "skill-specs contributors", "url": "https://github.com/sangayt1997/skill-specs"},
        "metadata": {
            "description": "Portable, evidence-based software engineering skills for AI coding agents.",
            "version": VERSION,
        },
        "plugins": plugins,
    }


def main() -> int:
    content = json.dumps(build(), indent=2) + "\n"
    if "--check" in sys.argv:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if current != content:
            print("marketplace.json is stale; run: python3 scripts/build_marketplace.py", file=sys.stderr)
            return 1
        return 0
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(content, encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} with {len(build()['plugins'])} plugins.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

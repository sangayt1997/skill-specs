#!/usr/bin/env python3
"""Deterministic skill-routing proxy eval (standard library only).

Ranks every skill against each eval prompt using TF-IDF cosine similarity over
the skill's `name` + `description` -- the only text an agent sees before it
decides to load a skill. It answers two cheap, reproducible questions:

1. Do should_trigger prompts rank their own skill near the top?
2. Do should_not_trigger prompts avoid ranking the skill first?
3. Which description pairs are lexically so similar that agents may confuse them?

This is a lexical proxy, not a model. Passing it does not prove an agent will
activate the skill; failing it is a strong hint that a description lacks the
words users actually type. See docs/evaluation.md for live and behavioral evals.

Usage:
  python3 scripts/eval_routing.py [--min-top3 PCT] [--max-false-top1 PCT]
                                  [--collision 0.45] [--verbose] [--json]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skills import parse_frontmatter  # noqa: E402

STOPWORDS = set(
    """a an and are as at be but by can do does for from has have how i if in into is it its
    me my not of on or our should so that the their them then there these this to use used
    using via want we what when where which while who why will with without you your
    this skill apply help need please make any all also like just get let""".split()
)


def stem(token: str) -> str:
    for suffix in ("ations", "ation", "ing", "ies", "ied", "es", "ed", "ly", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return token[: -len(suffix)] + ("y" if suffix in {"ies", "ied"} else "")
    return token


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9][a-z0-9+#.]*", text.lower().replace("-", " "))
    return [stem(w.strip(".")) for w in words if w.strip(".") not in STOPWORDS and len(w) > 1]


def load_skills() -> dict[str, str]:
    skills = {}
    for path in sorted((ROOT / "skills").glob("*/*/SKILL.md")):
        parsed = parse_frontmatter(path)
        if parsed:
            fields, _ = parsed
            skills[fields["name"]] = f"{fields['name']} {fields['name']} {fields['description']}"
    return skills


class Index:
    def __init__(self, docs: dict[str, str]):
        self.names = list(docs)
        tokenized = {n: tokenize(t) for n, t in docs.items()}
        df = Counter(tok for toks in tokenized.values() for tok in set(toks))
        n = len(docs)
        self.idf = {tok: math.log((1 + n) / (1 + c)) + 1 for tok, c in df.items()}
        self.vectors = {name: self.vector(toks) for name, toks in tokenized.items()}

    def vector(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        vec = {t: (1 + math.log(c)) * self.idf.get(t, 0.0) for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    @staticmethod
    def cosine(a: dict[str, float], b: dict[str, float]) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(t, 0.0) for t, v in a.items())

    def rank(self, text: str) -> list[tuple[str, float]]:
        q = self.vector(tokenize(text))
        scores = [(name, self.cosine(q, self.vectors[name])) for name in self.names]
        return sorted(scores, key=lambda item: item[1], reverse=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--min-top3", type=float, default=0.0, help="fail if top-3 hit rate %% is below this")
    parser.add_argument("--max-false-top1", type=float, default=100.0,
                        help="fail if %% of should_not_trigger prompts ranking the skill first exceeds this")
    parser.add_argument("--collision", type=float, default=0.45, help="report description pairs above this cosine")
    parser.add_argument("--verbose", action="store_true", help="list every miss")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args()

    skills = load_skills()
    index = Index(skills)

    positives = top1 = top3 = 0
    negatives = false_top1 = 0
    misses: list[str] = []
    per_skill: dict[str, dict[str, int]] = {}

    for path in sorted((ROOT / "tests" / "evals").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        skill = data["skill"]
        stats = per_skill.setdefault(skill, {"top1": 0, "top3": 0, "positives": 0, "false_top1": 0})
        for prompt in data.get("should_trigger", []):
            ranked = [name for name, _ in index.rank(prompt)]
            position = ranked.index(skill) + 1
            positives += 1
            stats["positives"] += 1
            if position == 1:
                top1 += 1
                stats["top1"] += 1
            if position <= 3:
                top3 += 1
                stats["top3"] += 1
            else:
                misses.append(f"MISS  {skill} ranked #{position} (top: {', '.join(ranked[:3])}) <- {prompt!r}")
        for item in data.get("should_not_trigger", []):
            ranked = [name for name, _ in index.rank(item["prompt"])]
            negatives += 1
            if ranked[0] == skill:
                false_top1 += 1
                stats["false_top1"] += 1
                better = item.get("better_skill") or "none"
                misses.append(f"FALSE {skill} ranked #1 (expected {better}) <- {item['prompt']!r}")

    collisions = []
    names = index.names
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            score = index.cosine(index.vectors[a], index.vectors[b])
            if score >= args.collision:
                collisions.append((score, a, b))
    collisions.sort(reverse=True)

    top1_pct = 100 * top1 / positives if positives else 0.0
    top3_pct = 100 * top3 / positives if positives else 0.0
    false_pct = 100 * false_top1 / negatives if negatives else 0.0

    if args.json:
        print(json.dumps({
            "skills": len(skills), "positives": positives, "negatives": negatives,
            "top1_pct": round(top1_pct, 1), "top3_pct": round(top3_pct, 1),
            "false_top1_pct": round(false_pct, 1),
            "collisions": [[round(s, 3), a, b] for s, a, b in collisions],
            "per_skill": per_skill,
        }, indent=2))
    else:
        print(f"Skills: {len(skills)}  should_trigger prompts: {positives}  should_not_trigger prompts: {negatives}")
        print(f"Top-1 hit rate: {top1_pct:.1f}%   Top-3 hit rate: {top3_pct:.1f}%")
        print(f"Near-miss prompts ranking the wrong skill first: {false_pct:.1f}%")
        weak = sorted(s for s, v in per_skill.items() if v["positives"] and v["top3"] / v["positives"] < 0.6)
        if weak:
            print(f"Skills with top-3 rate under 60%: {', '.join(weak)}")
        if collisions:
            print(f"Description pairs with cosine >= {args.collision}:")
            for score, a, b in collisions:
                print(f"  {score:.2f}  {a} <-> {b}")
        if args.verbose:
            print("\n".join(misses))

    failed = top3_pct < args.min_top3 or false_pct > args.max_false_top1
    if failed:
        print(f"Routing eval below threshold (top-3 >= {args.min_top3}%, false top-1 <= {args.max_false_top1}%).",
              file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

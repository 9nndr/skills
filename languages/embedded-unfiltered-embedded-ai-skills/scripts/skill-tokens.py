#!/usr/bin/env python3
"""Estimate skill discovery and reading costs with a reproducible lexical proxy."""
import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import re
import stat

import yaml

from library import ROOT

# Approximate punctuation, short words, and fragments of longer alphanumeric runs.
PARTS = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def estimate(text):
    return sum(max(1, (len(part.encode("utf-8")) + 5) // 6) for part in PARTS.findall(text))


def small_text(path):
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > 1024**2:
        raise ValueError(f"{path}: expected a regular text file of at most 1 MiB")
    with path.open("rb") as stream:
        data = stream.read(1024**2 + 1)
    if len(data) > 1024**2:
        raise ValueError(f"{path}: input grew beyond 1 MiB")
    return data.decode("utf-8")


def report(root):
    skills = []
    shared = defaultdict(list)
    keywords = {}
    for entry in sorted((root / "skills").glob("*/SKILL.md")):
        content = small_text(entry)
        parts = content.replace("\r\n", "\n").split("\n---\n", 1)
        if not content.startswith(("---\n", "---\r\n")) or len(parts) != 2:
            raise ValueError(f"invalid frontmatter: {entry}")
        metadata, body = parts[0][4:], parts[1]
        description = yaml.safe_load(metadata)["description"]
        name = entry.parent.name
        references = {
            str(ref.relative_to(entry.parent)): estimate(small_text(ref))
            for ref in sorted((entry.parent / "references").rglob("*.md"))
        }
        skills.append({
            "skill": name, "description": estimate(description),
            "skill_md": estimate(content), "references": references,
            "discovery": estimate(name) + estimate(description),
        })
        keywords[name] = {word for word in re.findall(r"[a-z]{4,}", description.lower())}
        for line in dict.fromkeys(body.splitlines()):
            normalized = " ".join(line.lower().split())
            if len(normalized.split()) >= 10:
                shared[normalized].append(name)
    duplicate_pairs = []
    for left, right in combinations(keywords, 2):
        union = keywords[left] | keywords[right]
        if union:
            score = len(keywords[left] & keywords[right]) / len(union)
            if score >= 0.25:
                duplicate_pairs.append({"skills": [left, right], "jaccard": round(score, 3)})
    instruction_candidates = [
        {"example": line[:140], "skills": names} for line, names in shared.items() if len(names) > 1
    ]
    global_file = root / "config" / "AGENTS.md"
    return {
        "skill_count": len(skills),
        "discovery_estimate": sum(skill["discovery"] for skill in skills),
        "description_estimate": sum(skill["description"] for skill in skills),
        "skill_md_estimate": sum(skill["skill_md"] for skill in skills),
        "reference_estimate": sum(sum(skill["references"].values()) for skill in skills),
        "global_agents_estimate": estimate(small_text(global_file)) if global_file.is_file() else None,
        "skills": skills,
        "metadata_similarity": sorted(duplicate_pairs, key=lambda pair: -pair["jaccard"]),
        "repeated_instruction_lines": sorted(instruction_candidates, key=lambda item: -len(item["skills"])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="checkout to inspect")
    parser.add_argument("--json", action="store_true", help="show all per-file results as JSON")
    parser.add_argument("--verbose", action="store_true", help="list per-skill and per-reference estimates")
    args = parser.parse_args()
    try:
        result = report(args.root)
        if not result["skill_count"]:
            raise ValueError("no skills found under the supplied checkout")
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        parser.exit(1, f"token report: {error}\n")
    if args.json:
        print(json.dumps(result, indent=2))
        return
    for field in ("skill_count", "discovery_estimate", "description_estimate", "skill_md_estimate",
                  "reference_estimate", "global_agents_estimate"):
        print(f"{field}: {result[field]}")
    print("Largest skills (estimated tokens):")
    for entry in sorted(result["skills"], key=lambda item: -item["skill_md"])[:5]:
        print(f"  {entry['skill']}: {entry['skill_md']}")
    print(f"Metadata similarity candidates: {len(result['metadata_similarity'])}")
    print(f"Repeated instruction lines: {len(result['repeated_instruction_lines'])}")
    if args.verbose:
        for item in result["skills"]:
            print(f"  {item['skill']}: {item['description']} description, {item['skill_md']} total")
            for name, tokens in item["references"].items():
                print(f"    {name}: {tokens}")
        for pair in result["metadata_similarity"]:
            print(f"  similarity {pair['jaccard']}: {', '.join(pair['skills'])}")
        for item in result["repeated_instruction_lines"]:
            print(f"  repeated in {len(item['skills'])} skills: {item['example']}")


if __name__ == "__main__":
    main()

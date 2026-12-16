#!/usr/bin/env python3
"""Validate the shape and internal links of the published skill collection."""

from __future__ import annotations

import re
import sys
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPOSITORY_ROOT / "skills"
EXPECTED_SKILLS = {
    "design-interface",
    "engineer-react",
    "engineer-react-native",
    "review-interface",
    "review-react",
    "review-react-native",
    "review-security",
    "secure-software",
}

NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MARKDOWN_LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
PLACEHOLDER_PATTERN = re.compile(r"\b(?:TODO|TBD|FIXME|XXX)\b|\[TODO", re.IGNORECASE)
REFERENCE_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.md$")


def parse_frontmatter(text: str, source: Path, errors: list[str]) -> dict[str, str]:
    if not text.startswith("---\n"):
        errors.append(f"{source}: missing opening frontmatter delimiter")
        return {}

    try:
        raw, _body = text[4:].split("\n---\n", 1)
    except ValueError:
        errors.append(f"{source}: missing closing frontmatter delimiter")
        return {}

    values: dict[str, str] = {}
    for line_number, line in enumerate(raw.splitlines(), start=2):
        if not line.strip() or ":" not in line:
            errors.append(f"{source}:{line_number}: invalid frontmatter line")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in values:
            errors.append(f"{source}:{line_number}: duplicate frontmatter key {key!r}")
        values[key] = value.strip()

    actual = set(values)
    required = {"name", "description"}
    if actual != required:
        errors.append(
            f"{source}: frontmatter keys must be exactly {sorted(required)}; got {sorted(actual)}"
        )
    return values


def quoted_yaml_value(text: str, key: str) -> str | None:
    match = re.search(rf'^  {re.escape(key)}:\s+"([^"]*)"\s*$', text, re.MULTILINE)
    return match.group(1) if match else None


def validate_markdown(source: Path, text: str, errors: list[str]) -> None:
    fence_count = sum(1 for line in text.splitlines() if line.startswith("```"))
    if fence_count % 2:
        errors.append(f"{source}: unclosed fenced code block")


def validate_agent_metadata(skill_name: str, source: Path, errors: list[str]) -> None:
    if not source.is_file():
        errors.append(f"{source}: required file is missing")
        return

    text = source.read_text(encoding="utf-8")
    display_name = quoted_yaml_value(text, "display_name")
    short_description = quoted_yaml_value(text, "short_description")
    default_prompt = quoted_yaml_value(text, "default_prompt")

    if not display_name:
        errors.append(f"{source}: display_name must be a non-empty quoted string")
    if not short_description:
        errors.append(f"{source}: short_description must be a non-empty quoted string")
    elif not 25 <= len(short_description) <= 64:
        errors.append(f"{source}: short_description must contain 25–64 characters")
    if not default_prompt:
        errors.append(f"{source}: default_prompt must be a non-empty quoted string")
    elif f"${skill_name}" not in default_prompt:
        errors.append(f"{source}: default_prompt must mention ${skill_name}")


def validate_local_links(
    skill_directory: Path, skill_text: str, errors: list[str]
) -> set[Path]:
    linked_files: set[Path] = set()
    for raw_target in MARKDOWN_LINK_PATTERN.findall(skill_text):
        target = raw_target.split("#", 1)[0]
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        resolved = (skill_directory / target).resolve()
        try:
            resolved.relative_to(skill_directory.resolve())
        except ValueError:
            errors.append(f"{skill_directory / 'SKILL.md'}: link escapes the skill: {raw_target}")
            continue
        if not resolved.is_file():
            errors.append(f"{skill_directory / 'SKILL.md'}: missing linked file {raw_target}")
        else:
            linked_files.add(resolved)
    return linked_files


def validate_skill(skill_directory: Path, errors: list[str]) -> int:
    skill_name = skill_directory.name
    skill_file = skill_directory / "SKILL.md"
    if not skill_file.is_file():
        errors.append(f"{skill_file}: required file is missing")
        return 0

    skill_text = skill_file.read_text(encoding="utf-8")
    validate_markdown(skill_file, skill_text, errors)
    line_count = len(skill_text.splitlines())
    if line_count >= 500:
        errors.append(f"{skill_file}: {line_count} lines; SKILL.md must stay under 500")

    frontmatter = parse_frontmatter(skill_text, skill_file, errors)
    declared_name = frontmatter.get("name")
    if declared_name != skill_name:
        errors.append(f"{skill_file}: name {declared_name!r} must match directory {skill_name!r}")
    if not NAME_PATTERN.fullmatch(skill_name):
        errors.append(f"{skill_file}: skill name must use lowercase kebab-case")
    if not frontmatter.get("description"):
        errors.append(f"{skill_file}: description must not be empty")

    validate_agent_metadata(skill_name, skill_directory / "agents" / "openai.yaml", errors)
    linked_files = validate_local_links(skill_directory, skill_text, errors)

    reference_directory = skill_directory / "references"
    reference_count = 0
    if reference_directory.exists():
        for reference in sorted(path for path in reference_directory.rglob("*") if path.is_file()):
            reference_count += 1
            if len(reference.relative_to(reference_directory).parts) != 1:
                errors.append(f"{reference}: references must stay one level deep")
            if not REFERENCE_NAME_PATTERN.fullmatch(reference.name):
                errors.append(f"{reference}: reference names must use lowercase kebab-case Markdown")
            if reference.resolve() not in linked_files:
                errors.append(f"{reference}: reference is not linked directly from SKILL.md")
            reference_text = reference.read_text(encoding="utf-8")
            if not reference_text.strip():
                errors.append(f"{reference}: reference must not be empty")
            validate_markdown(reference, reference_text, errors)

    for source in sorted(path for path in skill_directory.rglob("*") if path.is_file()):
        match = PLACEHOLDER_PATTERN.search(source.read_text(encoding="utf-8"))
        if match:
            errors.append(f"{source}: unfinished placeholder {match.group(0)!r}")

    return reference_count


def validate_repository_surface(errors: list[str]) -> None:
    readme = REPOSITORY_ROOT / "README.md"
    license_file = REPOSITORY_ROOT / "LICENSE"
    archive_guidance = REPOSITORY_ROOT / "old-notes" / "AGENTS.md"
    ignore_file = REPOSITORY_ROOT / ".gitignore"

    for required_file in (readme, license_file, archive_guidance, ignore_file):
        if not required_file.is_file():
            errors.append(f"{required_file}: required repository file is missing")
    if errors:
        return

    readme_text = readme.read_text(encoding="utf-8")
    validate_markdown(readme, readme_text, errors)
    for skill_name in sorted(EXPECTED_SKILLS):
        catalog_link = f"skills/{skill_name}/SKILL.md"
        if catalog_link not in readme_text:
            errors.append(f"{readme}: catalog must link to {catalog_link}")
        if f"${skill_name}" not in readme_text:
            errors.append(f"{readme}: usage examples must mention ${skill_name}")

    archive_text = archive_guidance.read_text(encoding="utf-8").lower()
    if "out of scope" not in archive_text or "do not read" not in archive_text:
        errors.append(f"{archive_guidance}: archive exclusion instructions are incomplete")

    ignored_paths = {
        line.strip()
        for line in ignore_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    if "/.references/" not in ignored_paths:
        errors.append(f"{ignore_file}: local research directory must be ignored at the root")


def main() -> int:
    errors: list[str] = []
    validate_repository_surface(errors)
    actual_skills = {path.name for path in SKILLS_ROOT.iterdir() if path.is_dir()}
    missing = EXPECTED_SKILLS - actual_skills
    unexpected = actual_skills - EXPECTED_SKILLS
    if missing:
        errors.append(f"skills/: missing catalog entries: {', '.join(sorted(missing))}")
    if unexpected:
        errors.append(f"skills/: unexpected catalog entries: {', '.join(sorted(unexpected))}")

    reference_count = 0
    for skill_name in sorted(EXPECTED_SKILLS & actual_skills):
        reference_count += validate_skill(SKILLS_ROOT / skill_name, errors)

    if errors:
        print("Skill checks failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated {len(EXPECTED_SKILLS)} skills and {reference_count} direct references.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# pylint: disable=invalid-name
"""
Parse Compose Multiplatform dependency tree files and extract dependencies with their final versions.

Supports the following dependency formats:
- group:artifact:version
- group:artifact:version -> finalVersion
- group:artifact:{strictly version} -> finalVersion

Usage: python3 compose-multiplatform-parse-dependencies.py [VERSION]
Example: python3 compose-multiplatform-parse-dependencies.py 1.10.0
"""

import re
import sys
import os
from pathlib import Path


def compare_versions(v1, v2):
    """Compare two version strings, return True if v1 > v2"""

    # Split version numbers into numeric lists for comparison
    def version_tuple(v):
        return tuple(map(int, v.split(".")))

    try:
        return version_tuple(v1) > version_tuple(v2)
    except (ValueError, AttributeError):
        # If unable to parse as version number, fall back to string comparison
        return v1 > v2


def parse_dependency_line(line):
    """Parse dependency line and extract group:artifact:version"""
    # Match formats:
    # - +--- org.jetbrains.kotlin:kotlin-stdlib:2.2.20
    # - |    +--- org.jetbrains.kotlin:kotlin-stdlib:1.9.24 -> 2.2.20
    # - +--- org.jetbrains.kotlin:kotlin-stdlib:{strictly 2.2.20} -> 2.2.20
    pattern = r"([a-zA-Z0-9_.-]+):([a-zA-Z0-9_.-]+):(?:\{strictly\s+)?([0-9.]+)(?:\})?(\s*->\s*([0-9.]+))?"
    match = re.search(pattern, line)
    if match:
        group = match.group(1)
        artifact = match.group(2)
        old_version = match.group(3)
        final_version = match.group(5) if match.group(5) else old_version
        return f"{group}:{artifact}", final_version
    return None, None


def parse_dependency_tree(file_path):
    """Parse dependency tree file and extract all dependencies with their final versions"""
    deps = {}

    if not os.path.exists(file_path):
        print(f"Error: File does not exist: {file_path}", file=sys.stderr)
        return None

    if os.path.getsize(file_path) == 0:
        print(f"Error: File is empty: {file_path}", file=sys.stderr)
        return None

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and configuration name lines
            if not line or line == "commonMainResolvableDependenciesMetadata":
                continue

            # Skip comment and description lines
            if line.startswith("(") or line.startswith("(*)") or "Indicates" in line:
                continue

            key, version = parse_dependency_line(line)
            if key and version:
                # If dependency already exists, keep the larger version number (usually the final resolved version)
                if key not in deps or compare_versions(version, deps[key]):
                    deps[key] = version

    return deps


def categorize_dependencies(deps):
    """Categorize dependencies by type"""
    categories = {
        "Kotlin": {},
        "Kotlinx": {},
        "Skiko": {},
        "Compose Multiplatform": {},
        "JetBrains AndroidX Lifecycle": {},
        "JetBrains AndroidX SavedState": {},
        "AndroidX": {},
    }

    for key, version in deps.items():
        if key.startswith("org.jetbrains.kotlin:kotlin-"):
            artifact = key.replace("org.jetbrains.kotlin:kotlin-", "")
            categories["Kotlin"][f"org.jetbrains.kotlin:kotlin-{artifact}"] = version
        elif key.startswith("org.jetbrains.kotlinx:"):
            categories["Kotlinx"][key] = version
        elif key.startswith("org.jetbrains.skiko:"):
            categories["Skiko"][key] = version
        elif key.startswith("org.jetbrains.compose."):
            categories["Compose Multiplatform"][key] = version
        elif key.startswith("org.jetbrains.androidx.lifecycle:"):
            categories["JetBrains AndroidX Lifecycle"][key] = version
        elif key.startswith("org.jetbrains.androidx.savedstate:"):
            categories["JetBrains AndroidX SavedState"][key] = version
        elif key.startswith("androidx."):
            categories["AndroidX"][key] = version

    return categories


def format_output(version, deps, all_deps=False, output_file=None):
    """Format output"""
    lines = []
    lines.append(f"# Compose Multiplatform {version} Dependencies")
    lines.append("")

    categories = categorize_dependencies(deps)

    # Output key dependency groups
    for category_name, category_deps in categories.items():
        if category_deps:
            lines.append(f"## {category_name}")
            lines.append("")  # Add empty line after title (MD022)
            for key in sorted(category_deps.keys()):
                lines.append(f"- `{key}`: **{category_deps[key]}**")
            lines.append("")  # Add empty line after list (MD032)

    # If output all dependencies is specified
    if all_deps:
        other_deps = {}
        categorized_keys = set()
        for category_deps in categories.values():
            categorized_keys.update(category_deps.keys())

        for key, version in deps.items():
            if key not in categorized_keys:
                other_deps[key] = version

        if other_deps:
            lines.append("## Other Dependencies")
            lines.append("")  # Add empty line after title (MD022)
            for key in sorted(other_deps.keys()):
                lines.append(f"- `{key}`: **{other_deps[key]}**")
            lines.append("")  # Add empty line after list (MD032)

    output_text = "\n".join(lines)

    # If output file is specified, write to file
    if output_file:
        # Ensure directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Write directly to file
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(output_text)
            print(f"[OK] Dependency report saved to: {output_file}", file=sys.stderr)
        except (PermissionError, OSError) as e:
            print(f"[FAIL] Unable to write file {output_file}: {e}", file=sys.stderr)
            print("\n" + output_text)  # Output to console as fallback
    else:
        # Otherwise output to console
        print(output_text)


def get_available_versions(results_dir):
    """Get all available versions"""
    versions = []
    if not results_dir.exists():
        return versions

    for file in results_dir.glob("compose-multiplatform-dependencies-*.txt"):
        # Extract version number: compose-multiplatform-dependencies-1.10.0.txt -> 1.10.0
        match = re.search(
            r"compose-multiplatform-dependencies-([0-9.]+)\.txt$", file.name
        )
        if match:
            version = match.group(1)
            # Check if file is not empty
            if file.stat().st_size > 0:
                versions.append(version)

    # Sort by version number
    versions.sort(key=lambda v: tuple(map(int, v.split("."))))
    return versions


def process_version(version, results_dir, references_dir, all_deps=False):
    """Process a single version"""
    input_file = results_dir / f"compose-multiplatform-dependencies-{version}.txt"
    output_file = references_dir / f"compose-multiplatform-dependencies-{version}.md"

    deps = parse_dependency_tree(input_file)
    if deps is None:
        print(f"[SKIP] {version}: Skipped (file does not exist or is empty)", file=sys.stderr)
        return False

    if not deps:
        print(f"[SKIP] {version}: Skipped (no dependencies found)", file=sys.stderr)
        return False

    format_output(version, deps, all_deps, output_file)
    return True


def main():
    """Main function: Parse command line arguments and process dependency tree files."""
    if len(sys.argv) < 2:
        print(
            "Usage: python3 compose-multiplatform-parse-dependencies.py VERSION [--all]",
            file=sys.stderr,
        )
        print(
            "      python3 compose-multiplatform-parse-dependencies.py --all-versions [--all]",
            file=sys.stderr,
        )
        print(
            "Example: python3 compose-multiplatform-parse-dependencies.py 1.10.0",
            file=sys.stderr,
        )
        print(
            "      python3 compose-multiplatform-parse-dependencies.py 1.10.0 --all  # Output all dependencies",
            file=sys.stderr,
        )
        print(
            "      python3 compose-multiplatform-parse-dependencies.py --all-versions  # Process all available versions",
            file=sys.stderr,
        )
        sys.exit(1)

    all_deps = "--all" in sys.argv

    # Script is in scripts/ directory, need to go back to project root
    script_dir = Path(__file__).parent
    skill_dir = script_dir.parent
    results_dir = (
        skill_dir
        / "assets"
        / "dependency-checker"
        / "compose-multiplatform-checker"
        / "results"
    )
    references_dir = skill_dir / "references"

    # Ensure directories exist
    results_dir.mkdir(parents=True, exist_ok=True)
    references_dir.mkdir(parents=True, exist_ok=True)

    # Check if processing all versions
    if sys.argv[1] == "--all-versions":
        versions = get_available_versions(results_dir)
        if not versions:
            print("Error: No available dependency tree files found", file=sys.stderr)
            sys.exit(1)

        print(f"Found {len(versions)} versions: {', '.join(versions)}", file=sys.stderr)
        print("", file=sys.stderr)

        success_count = 0
        for version in versions:
            if process_version(version, results_dir, references_dir, all_deps):
                success_count += 1

        print("", file=sys.stderr)
        print(
            f"[OK] Complete: {success_count}/{len(versions)} versions processed successfully", file=sys.stderr
        )
    else:
        # Process single version
        version = sys.argv[1]
        if not process_version(version, results_dir, references_dir, all_deps):
            sys.exit(1)


if __name__ == "__main__":
    main()

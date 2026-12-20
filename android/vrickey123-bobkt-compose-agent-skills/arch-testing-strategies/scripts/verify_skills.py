#!/usr/bin/env python3
"""
verify_skills.py - Comprehensive Skill Assertion Testing & Automated Verification

Automated test suite verifying:
1. agentskills.io specification compliance (frontmatter, structure, references, assets).
2. Markdown relative link integrity across all skills.
3. Kotlin template syntax & brace balancing.
4. Return Zero & Clean Architecture rule assertions across the 5-Layer Test Pyramid:
   - Layer 1: Zero Android framework imports in -api UseCases and Mappers.
   - Layer 2: MainDispatcherRule usage and SharingStarted.WhileSubscribed(5_000) debounce.
   - Layer 3: Robolectric AndroidJUnit4 runner in Room DAO and WorkManager local tests.
   - Layer 4: Paparazzi / createComposeRule headless execution.
   - Layer 5: Hilt test rule ordering (order = 0 before order = 1).
   - Clean Architecture: UI -> Domain (-api) <- Data (no -api importing -data).
5. Microsoft testing workflow scenarios and acceptance criteria.
6. README.md Template Classes & Composables lists all Template.md files with links.

Usage:
    python3 arch-testing-strategies/scripts/verify_skills.py [OPTIONS]

Options:
    --all              Run all test suites (default).
    --spec             Check agentskills.io specification compliance.
    --links            Verify relative markdown link integrity.
    --syntax           Validate Kotlin template brace balancing and syntax.
    --rules            Assert 5-layer test pyramid and Clean Architecture rules.
    --scenarios        Verify Microsoft testing scenarios & acceptance criteria.
    --readme           Verify README.md Template Classes & Composables lists all templates with links.
    --skill <name>     Filter assertions to a specific skill directory.
    --verbose          Display detailed check execution logs.
"""

import argparse
import os
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Set, Tuple

# Terminal color escape codes
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
BOLD = "\033[1m"
RESET = "\033[0m"


class VerificationResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        self.errors: List[str] = []
        self.warning_messages: List[str] = []

    def add_pass(self):
        self.passed += 1

    def add_fail(self, error: str):
        self.failed += 1
        self.errors.append(error)

    def add_warning(self, msg: str):
        self.warnings += 1
        self.warning_messages.append(msg)


def find_skill_directories(root_dir: Path) -> List[Path]:
    """Find all top-level directories containing a SKILL.md file."""
    skills = []
    for item in sorted(root_dir.iterdir()):
        if item.is_dir() and not item.name.startswith((".", "assets", "gradle", "build", "tests")):
            skill_file = item / "SKILL.md"
            if skill_file.exists():
                skills.append(item)
    return skills


def extract_code_blocks(content: str) -> List[Tuple[str, str, int]]:
    """Extract code blocks with language, code content, and starting line number."""
    blocks = []
    lines = content.splitlines()
    in_block = False
    lang = ""
    cur_lines = []
    start_line = 0

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_block:
                blocks.append((lang, "\n".join(cur_lines), start_line))
                in_block = False
                cur_lines = []
                lang = ""
            else:
                in_block = True
                lang = stripped[3:].strip().lower()
                start_line = idx
        elif in_block:
            cur_lines.append(line)
    return blocks


def verify_agentskills_spec(skill_dir: Path, result: VerificationResult, verbose: bool = False):
    """Verify agentskills.io specification compliance."""
    skill_name = skill_dir.name
    skill_file = skill_dir / "SKILL.md"

    if verbose:
        print(f"  [SPEC] Checking {skill_name}...")

    # 1. Check SKILL.md exists
    if not skill_file.exists():
        result.add_fail(f"{skill_name}: Missing SKILL.md root file")
        return

    content = skill_file.read_text(encoding="utf-8")

    # 2. Check YAML frontmatter delimiter
    if not content.startswith("---"):
        result.add_fail(f"{skill_name}/SKILL.md: Frontmatter does not start with '---'")
        return

    parts = content.split("---", 2)
    if len(parts) < 3:
        result.add_fail(f"{skill_name}/SKILL.md: Unclosed YAML frontmatter (missing ending '---')")
        return

    frontmatter = parts[1]

    # 3. Check name: field in frontmatter
    name_match = re.search(r"^name:\s*([a-zA-Z0-9_-]+)", frontmatter, re.MULTILINE)
    if not name_match:
        result.add_fail(f"{skill_name}/SKILL.md: Missing or invalid 'name' in YAML frontmatter")
    else:
        declared_name = name_match.group(1).strip()
        if declared_name != skill_name:
            result.add_warning(f"{skill_name}/SKILL.md: Declared name '{declared_name}' differs from directory name '{skill_name}'")
        result.add_pass()

    # 4. Check description: field in frontmatter
    desc_match = re.search(r"^description:\s*(.+)", frontmatter, re.MULTILINE)
    if not desc_match or len(desc_match.group(1).strip()) < 15:
        result.add_fail(f"{skill_name}/SKILL.md: Missing or too short 'description' (<15 chars) in frontmatter")
    else:
        result.add_pass()

    # 5. Check canonical subdirectories: references/ and assets/
    refs_dir = skill_dir / "references"
    assets_dir = skill_dir / "assets"

    if not refs_dir.is_dir():
        result.add_fail(f"{skill_name}: Missing canonical 'references/' directory")
    else:
        doc_file = refs_dir / "documentation.md"
        if not doc_file.exists():
            result.add_warning(f"{skill_name}: Missing 'references/documentation.md'")
        else:
            result.add_pass()

    if not assets_dir.is_dir():
        result.add_warning(f"{skill_name}: Missing canonical 'assets/' directory")
    else:
        result.add_pass()

    # 6. Check description length <= 250 characters
    if desc_match:
        desc_len = len(desc_match.group(1).strip())
        if desc_len > 300:
            result.add_fail(f"{skill_name}/SKILL.md: Frontmatter description exceeds budget ({desc_len} chars > 300 max)")
        elif desc_len > 250:
            result.add_warning(f"{skill_name}/SKILL.md: Frontmatter description exceeds recommended target ({desc_len} chars > 250)")
        else:
            result.add_pass()

    # 7. Check SKILL.md line budget (<= 85 lines)
    skill_lines = len(content.splitlines())
    if skill_lines > 85:
        result.add_fail(f"{skill_name}/SKILL.md: Line budget exceeded ({skill_lines} lines > 85 max)")
    elif skill_lines > 75:
        result.add_warning(f"{skill_name}/SKILL.md: Line count ({skill_lines} lines) approaches budget threshold")
    else:
        result.add_pass()

    # 8. Check SKILL.md structural sections (Key Concepts and Trigger Phrases)
    if "## Key Concepts" not in content:
        result.add_fail(f"{skill_name}/SKILL.md: Missing canonical '## Key Concepts' section")
    else:
        result.add_pass()

    if "## Trigger Phrases" not in content:
        result.add_fail(f"{skill_name}/SKILL.md: Missing canonical '## Trigger Phrases' section")
    else:
        result.add_pass()

    # 9. Check documentation.md line budget (<= 165 lines) and structure
    if refs_dir.is_dir():
        doc_file = refs_dir / "documentation.md"
        if doc_file.exists():
            doc_content = doc_file.read_text(encoding="utf-8")
            doc_lines = len(doc_content.splitlines())
            if doc_lines > 165:
                result.add_fail(f"{skill_name}/references/documentation.md: Line budget exceeded ({doc_lines} lines > 165 max)")
            elif doc_lines > 160:
                result.add_warning(f"{skill_name}/references/documentation.md: Line count ({doc_lines} lines) approaches budget threshold")
            else:
                result.add_pass()

            if "## Component Overview" not in doc_content:
                result.add_fail(f"{skill_name}/references/documentation.md: Missing '## Component Overview' section")
            else:
                result.add_pass()

            if not ("## Anti-Patterns" in doc_content):
                result.add_fail(f"{skill_name}/references/documentation.md: Missing '## Anti-Patterns' section")
            else:
                result.add_pass()


def verify_link_integrity(root_dir: Path, skill_dir: Path, result: VerificationResult, verbose: bool = False):
    """Verify relative markdown link integrity across all markdown files in a skill."""
    skill_name = skill_dir.name
    md_files = list(skill_dir.rglob("*.md"))

    # Regex matching markdown links: [label](target)
    link_pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8", errors="replace")
        for line_no, line in enumerate(content.splitlines(), start=1):
            for match in link_pattern.finditer(line):
                target = match.group(2).strip()

                # Skip non-file links
                if target.startswith(("http://", "https://", "mailto:", "conversation://", "file://")):
                    continue
                if target.startswith("#"):
                    # Section anchor
                    continue

                # Strip in-page anchor if present: path/to/file#anchor
                target_path = target.split("#")[0].strip()
                if not target_path:
                    continue

                # Resolve target path relative to the current markdown file
                resolved_path = (md_file.parent / target_path).resolve()

                if not resolved_path.exists():
                    result.add_fail(
                        f"Broken link in {md_file.relative_to(root_dir)}:L{line_no} -> '{target}' (resolved to {resolved_path})"
                    )
                else:
                    result.add_pass()


def check_balanced_braces(code: str) -> Tuple[bool, str]:
    """Verify balanced parentheses, brackets, and braces in Kotlin code blocks."""
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    in_single_line_comment = False
    in_multi_line_comment = False
    in_string = False
    in_char = False
    escape = False

    lines = code.splitlines()
    for line_idx, line in enumerate(lines, 1):
        i = 0
        while i < len(line):
            ch = line[i]

            if in_single_line_comment:
                break

            if in_multi_line_comment:
                if ch == '*' and i + 1 < len(line) and line[i + 1] == '/':
                    in_multi_line_comment = False
                    i += 2
                    continue
                i += 1
                continue

            if in_string:
                if escape:
                    escape = False
                elif ch == '\\':
                    escape = True
                elif ch == '"':
                    in_string = False
                i += 1
                continue

            if in_char:
                if escape:
                    escape = False
                elif ch == '\\':
                    escape = True
                elif ch == '\'':
                    in_char = False
                i += 1
                continue

            # Check comments
            if ch == '/' and i + 1 < len(line):
                if line[i + 1] == '/':
                    in_single_line_comment = True
                    break
                elif line[i + 1] == '*':
                    in_multi_line_comment = True
                    i += 2
                    continue

            # Check strings
            if ch == '"':
                in_string = True
                i += 1
                continue
            if ch == '\'':
                in_char = True
                i += 1
                continue

            # Check delimiters
            if ch in '({[':
                stack.append((ch, line_idx, i + 1))
            elif ch in ')}]':
                expected = pairs[ch]
                if not stack:
                    return False, f"Unexpected closing '{ch}' at line {line_idx}:{i + 1}"
                top, top_line, top_col = stack.pop()
                if top != expected:
                    return False, f"Mismatched closing '{ch}' at line {line_idx}:{i + 1} (expected matching for '{top}' from line {top_line}:{top_col})"

            i += 1
        in_single_line_comment = False

    if stack:
        top, top_line, top_col = stack[-1]
        return False, f"Unclosed opening '{top}' from line {top_line}:{top_col}"

    return True, "OK"


def verify_kotlin_syntax(root_dir: Path, skill_dir: Path, result: VerificationResult, verbose: bool = False):
    """Extract and validate Kotlin code blocks in all markdown files."""
    for md_file in skill_dir.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8", errors="replace")
        blocks = extract_code_blocks(content)

        for block_idx, (lang, code, start_line) in enumerate(blocks, start=1):
            is_kotlin = lang in ("kotlin", "kt") or (
                lang == "" and md_file.name.endswith("Template.md") and any(
                    kw in code for kw in ("package ", "class ", "interface ", "fun ", "val ", "var ", "import ")
                )
            )
            if is_kotlin and code.strip():
                balanced, msg = check_balanced_braces(code)
                if not balanced:
                    result.add_fail(f"{md_file.relative_to(root_dir)} block #{block_idx} (L{start_line}): {msg}")
                else:
                    result.add_pass()


def verify_architectural_rules(root_dir: Path, skill_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Assert 5-Layer Test Pyramid & Clean Architecture invariants:
    - Rule 1 (Layer 1 Zero Android Imports): Domain UseCase templates must not import android.*
    - Rule 2 (Layer 2 Injectable Dispatchers): ViewModel tests must use MainDispatcherRule or TestDispatcher
    - Rule 3 (Layer 2 WhileSubscribed Debounce): ViewModel StateFlows must use WhileSubscribed(5_000)
    - Rule 4 (Layer 3 Robolectric Environment): Local storage / worker tests must use AndroidJUnit4
    - Rule 5 (Layer 4 Screenshot Testing): Paparazzi snapshot tests must configure Paparazzi rule
    - Rule 6 (Layer 5 Rule Ordering): HiltAndroidRule order = 0 before createAndroidComposeRule order = 1
    - Rule 7 (Clean Architecture Boundary Invariant): -api code blocks must never import from -data
    - Rule 8 (AppDatabase Name Customization): AppDatabase file name must not be equal to 'fooApp-appdatabase.db'
    """
    skill_name = skill_dir.name

    for md_file in skill_dir.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8", errors="replace")
        code_blocks = extract_code_blocks(content)

        # Rule 1: Layer 1 Domain UseCase Pure JVM Isolation & Statelessness
        if "UseCase" in md_file.name or skill_name == "domain-usecase":
            # 1. Zero Android Platform Imports
            if re.search(r"^\s*import\s+(android\.|androidx\.)", content, re.MULTILINE):
                result.add_fail(
                    f"Clean Architecture Violation in {md_file.relative_to(root_dir)}: "
                    "Domain UseCase template contains Android platform imports (android.* or androidx.*). UseCases must be pure Kotlin."
                )
            else:
                result.add_pass()

            # 2. Statelessness Invariant (No mutable var fields or mutable state streams inside UseCase)
            for block_idx, (lang, code, start_line) in enumerate(code_blocks, 1):
                if "class " in code and "UseCase" in code:
                    if re.search(r"^\s*(private\s+)?var\s+", code, re.MULTILINE):
                        result.add_fail(
                            f"Statelessness Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                            "Domain UseCase class declares mutable 'var' field. UseCases must be stateless."
                        )
                    else:
                        result.add_pass()

                    if re.search(r"MutableStateFlow|MutableLiveData", code):
                        result.add_fail(
                            f"Statelessness Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                            "Domain UseCase holds mutable state stream (MutableStateFlow/MutableLiveData). UseCases must be stateless."
                        )
                    else:
                        result.add_pass()

        # Rule 2: Layer 2 ViewModel Coroutines Test Dispatcher
        if "ViewModelCoroutinesTest" in md_file.name or ("ViewModel" in md_file.name and "runTest" in content):
            if "MainDispatcherRule" not in content and "TestDispatcher" not in content and "Dispatchers.setMain" not in content:
                result.add_fail(f"Layer 2 Invariant Violation in {md_file.relative_to(root_dir)}: ViewModel test does not bind MainDispatcherRule or TestDispatcher")
            else:
                result.add_pass()

        # Rule 3: Layer 2 WhileSubscribed Debounce in ViewModels
        if "ViewModelTemplate" in md_file.name and "SharingStarted" in content:
            if "WhileSubscribed(5_000)" not in content and "WhileSubscribed(5000)" not in content:
                result.add_warning(f"Return Zero Invariant in {md_file.relative_to(root_dir)}: StateFlow does not use WhileSubscribed(5_000)")
            else:
                result.add_pass()

        # Rule 4: Layer 3 Robolectric Local Storage
        if "RobolectricTest" in md_file.name:
            if "AndroidJUnit4" not in content:
                result.add_fail(f"Layer 3 Violation in {md_file.relative_to(root_dir)}: Robolectric test missing @RunWith(AndroidJUnit4::class)")
            else:
                result.add_pass()

        # Rule 5: Layer 4 Paparazzi Golden Screenshot
        if "Paparazzi" in md_file.name and "Test" in md_file.name:
            if "Paparazzi" not in content or "paparazzi.snapshot" not in content:
                result.add_fail(f"Layer 4 Violation in {md_file.relative_to(root_dir)}: Paparazzi test template missing paparazzi.snapshot invocation")
            else:
                result.add_pass()

        # Rule 6: Layer 5 Hilt Rule Ordering Invariant
        if not md_file.name.endswith("PromptTemplate.md") and ("NavigationE2E" in md_file.name or ("HiltAndroidTest" in content and "createAndroidComposeRule" in content)):
            hilt_order_match = re.search(r"@get:Rule\(order\s*=\s*0\)\s*val\s+hiltRule\s*=\s*HiltAndroidRule", content)
            compose_order_match = re.search(r"@get:Rule\(order\s*=\s*1\)\s*val\s+composeTestRule\s*=\s*createAndroidComposeRule", content)

            if not hilt_order_match or not compose_order_match:
                result.add_fail(
                    f"Layer 5 Invariant Violation in {md_file.relative_to(root_dir)}: Test rule ordering incorrect. "
                    "HiltAndroidRule MUST have order = 0, and createAndroidComposeRule MUST have order = 1."
                )
            else:
                result.add_pass()

        # Rule 7: Clean Architecture Boundary Defense (API cannot import Data)
        # Check per code-block: If a Kotlin block declares `package ...api...`, it must NOT import from `...data...`
        for block_idx, (lang, code, start_line) in enumerate(code_blocks, 1):
            if any(p in code for p in ("package com.example.fooapp.feature.", "package com.example.fooapp.core.")):
                package_match = re.search(r"^\s*package\s+([a-zA-Z0-9_.]+)", code, re.MULTILINE)
                if package_match:
                    pkg = package_match.group(1)
                    if ".api" in pkg:
                        data_import_match = re.search(r"^\s*import\s+com\.example\.(?:fooapp\.)?feature\.[^.]+\.data\.", code, re.MULTILINE)
                        if data_import_match:
                            result.add_fail(
                                f"Clean Architecture Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                                f"API package '{pkg}' imports from feature data layer: {data_import_match.group(0).strip()}"
                            )
                        else:
                            result.add_pass()

        # Rule 8: AppDatabase File Name Customization
        # In any Hilt module or Room database builder code, verify that the AppDatabase file name
        # is not equal to "fooApp-appdatabase.db" and that "fooApp" was replaced with the consuming project's app name.
        if md_file.name == "AppDatabaseHiltModuleTemplate.md":
            if 'Replace "fooApp" with your app name' in content:
                result.add_pass()
            else:
                result.add_fail(
                    f"{md_file.relative_to(root_dir)}: Missing comment instructing to replace 'fooApp' with app name"
                )
        elif md_file.name.endswith(".md") and not md_file.name.endswith("PromptTemplate.md") and "acceptance-criteria" not in md_file.name:
            if "databaseBuilder" in content and "AppDatabase" in content:
                if '"fooApp-appdatabase.db"' in content:
                    result.add_fail(
                        f"Database Name Invariant Violation in {md_file.relative_to(root_dir)}: "
                        "AppDatabase file name is equal to 'fooApp-appdatabase.db'. "
                        "'fooApp' must be replaced with the consuming project's app name."
                    )
                else:
                    result.add_pass()

        if md_file.name == "ArchitectureVerificationPromptTemplate.md":
            if "fooApp-appdatabase.db" in content and "Rule 9" in content:
                result.add_pass()
            else:
                result.add_fail(
                    f"{md_file.relative_to(root_dir)}: Missing Rule 9 verification that "
                    "AppDatabase file name is not equal to 'fooApp-appdatabase.db'"
                )

        # Rule 10: Repository L1 & L2 Caching Invariant
        if ("Repository" in md_file.name or skill_name == "data-repository") and "class OfflineFirst" in content:
            has_l1 = bool(re.search(r"MutableStateFlow|L1|l1Cache", content))
            has_l2 = bool(re.search(r"Dao|RoomDatabase|L2|Room", content))

            if not has_l1:
                result.add_fail(
                    f"Repository L1 Cache Violation in {md_file.relative_to(root_dir)}: "
                    "OfflineFirst repository template is missing L1 in-memory cache implementation (e.g., MutableStateFlow)"
                )
            else:
                result.add_pass()

            if not has_l2:
                result.add_fail(
                    f"Repository L2 Cache Violation in {md_file.relative_to(root_dir)}: "
                    "OfflineFirst repository template is missing L2 Room persistence cache implementation (e.g., Dao / RoomDatabase)"
                )
            else:
                result.add_pass()

        # Rule 13: ViewModel UseCase Boundary Invariant (No Direct Repository Calls for Observe / Refresh)
        if ("ViewModel" in md_file.name or skill_name == "ui-viewmodel") and not md_file.name.endswith("Test.md"):
            for block_idx, (lang, code, start_line) in enumerate(code_blocks, 1):
                if "class " in code and "ViewModel" in code:
                    repo_call_match = re.search(r"\b[a-zA-Z0-9_]*Repository\s*\.\s*(observe|refresh)", code)
                    if repo_call_match:
                        result.add_fail(
                            f"ViewModel UseCase Boundary Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                            f"ViewModel directly invokes repository method '{repo_call_match.group(0)}'. "
                            "ViewModels must consume UseCases (e.g., ObserveFooItemsUseCase, RefreshFooItemsUseCase) for observe and refresh operations."
                        )
                    else:
                        result.add_pass()

                    cast_match = re.search(r"\bas\s+[A-Za-z0-9_]*UiState\b", code)
                    if cast_match:
                        result.add_fail(
                            f"ViewModel Type Safety Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                            f"ViewModel uses unsafe type cast '{cast_match.group(0)}'. "
                            "ViewModels must use explicit type parameter mapping '.map<T, R> { ... }' instead of unsafe 'as UiState' casts."
                        )
                    else:
                        result.add_pass()

        # Rule 15: Core-Network Serialization Opt-In Invariant
        if skill_name == "core-network" or "RemoteDataSource" in md_file.name or ("Network" in md_file.name and "Template" in md_file.name):
            for block_idx, (lang, code, start_line) in enumerate(code_blocks, 1):
                if any(kw in code for kw in ("RemoteDataSource", "RetrofitRemoteDataSource", "NetworkItem", "NetworkDetail", "NetworkItemsPage")):
                    has_internal_ser_import = "import kotlinx.serialization.InternalSerializationApi" in code
                    has_opt_in_or_anno = ("@OptIn(InternalSerializationApi::class)" in code or "@InternalSerializationApi" in code)

                    if not has_internal_ser_import or not has_opt_in_or_anno:
                        result.add_fail(
                            f"Core-Network Serialization Invariant Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                            "Network models or client interfaces are missing 'import kotlinx.serialization.InternalSerializationApi' "
                            "or '@OptIn(InternalSerializationApi::class)' / '@InternalSerializationApi' annotation."
                        )
                    else:
                        result.add_pass()

        # Rule 16: Core UI Component Dedicated @Preview Invariant
        if ("Component" in md_file.name or skill_name == "core-ui" or "ui-screen" in skill_name) and not md_file.name.endswith("Test.md"):
            for block_idx, (lang, code, start_line) in enumerate(code_blocks, 1):
                if "@Composable" in code and ("Headline" in code or "Card" in code or "Body" in code or "Row" in code or "State" in code):
                    if "@Preview" not in code:
                        result.add_fail(
                            f"UI Hierarchy Preview Violation in {md_file.relative_to(root_dir)} (L{start_line}): "
                            "UI Component or Card composable is missing a dedicated @Preview annotation."
                        )
                    else:
                        result.add_pass()

        # Rule 12: Three-Model Mapper Function Usage Invariant
        if ("Repository" in md_file.name or skill_name == "data-repository") and "class OfflineFirst" in content:
            has_to_domain_mapper = bool(re.search(r"\.toDomain\(\)", content))

            if not has_to_domain_mapper:
                result.add_fail(
                    f"Repository Mapper Violation in {md_file.relative_to(root_dir)}: "
                    "OfflineFirst repository template is missing '.toDomain()' mapper function call for parsing entities/wire models into domain models"
                )
            else:
                result.add_pass()


def verify_test_scenarios(root_dir: Path, skill_dir: Path, result: VerificationResult, verbose: bool = False):
    """Verify Microsoft testing workflow scenarios and acceptance criteria."""
    skill_name = skill_dir.name
    scenario_dir = root_dir / "tests" / "scenarios" / skill_name
    criteria_file = scenario_dir / "acceptance-criteria.md"
    scenarios_yaml = scenario_dir / "scenarios.yaml"

    if verbose:
        print(f"  [SCENARIOS] Checking {skill_name} test scenarios...")

    # 1. Check acceptance-criteria.md exists and contains canonical section
    if criteria_file.exists():
        result.add_pass()
        content = criteria_file.read_text(encoding="utf-8")
        if "## 1. Correct Import Patterns" in content:
            result.add_pass()
        else:
            result.add_fail(f"{skill_name}: acceptance-criteria.md missing '## 1. Correct Import Patterns'")
    else:
        result.add_fail(f"{skill_name}: Missing tests/scenarios/{skill_name}/acceptance-criteria.md")

    # 2. Check scenarios.yaml exists and contains scenarios
    if scenarios_yaml.exists():
        result.add_pass()
        content = scenarios_yaml.read_text(encoding="utf-8")
        if "scenarios:" in content:
            result.add_pass()
        else:
            result.add_fail(f"{skill_name}: scenarios.yaml missing 'scenarios:' list")
    else:
        result.add_fail(f"{skill_name}: Missing tests/scenarios/{skill_name}/scenarios.yaml")


def verify_prompt_scaffolding_patterns(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that the three scaffolding prompts:
    - Pattern 1: List Prompt
    - Pattern 1: Detail Prompt
    - Pattern 2: Detail Prompt
    are defined consistently and tested via scenarios in tests/scenarios/arch-template-driven-agent-framework/scenarios.yaml.
    """
    if verbose:
        print("  [SCAFFOLDING] Checking 3-prompt scaffolding definitions and scenarios...")

    # 1. Verify PROMPT.md defines all three prompt subheadings
    prompt_file = root_dir / "PROMPT.md"
    if not prompt_file.exists():
        result.add_fail("Missing root PROMPT.md file")
    else:
        content = prompt_file.read_text(encoding="utf-8")
        for subhead in ["_Pattern 1: List Prompt_", "_Pattern 1: Detail Prompt_", "_Pattern 2: Detail Prompt_"]:
            if subhead in content:
                result.add_pass()
            else:
                result.add_fail(f"PROMPT.md missing prompt subheading: '{subhead}'")

    # 2. Verify FeatureScaffoldingPromptTemplate.md defines the 3 prompts
    template_file = root_dir / "arch-template-driven-agent-framework" / "assets" / "FeatureScaffoldingPromptTemplate.md"
    if not template_file.exists():
        result.add_fail("Missing FeatureScaffoldingPromptTemplate.md")
    else:
        t_content = template_file.read_text(encoding="utf-8")
        for subhead in ["_Pattern 1: List Prompt_", "_Pattern 1: Detail Prompt_", "_Pattern 2: Detail Prompt_"]:
            if subhead in t_content:
                result.add_pass()
            else:
                result.add_fail(f"FeatureScaffoldingPromptTemplate.md missing prompt subheading: '{subhead}'")

    # 3. Verify tests/scenarios/arch-template-driven-agent-framework/scenarios.yaml contains the 3 scenarios
    scenarios_yaml = root_dir / "tests" / "scenarios" / "arch-template-driven-agent-framework" / "scenarios.yaml"
    if not scenarios_yaml.exists():
        result.add_fail("Missing tests/scenarios/arch-template-driven-agent-framework/scenarios.yaml")
    else:
        s_content = scenarios_yaml.read_text(encoding="utf-8")
        expected_scenarios = [
            "pattern1_list_prompt_scaffolding",
            "pattern1_detail_prompt_scaffolding",
            "pattern2_detail_prompt_scaffolding",
        ]
        for s_name in expected_scenarios:
            if s_name in s_content:
                result.add_pass()
            else:
                result.add_fail(f"scenarios.yaml missing scenario: '{s_name}'")


def verify_readme_templates(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that README.md's '## Template Classes & Composables' section:
    1. Exists and contains markdown links.
    2. Lists every Template.md file (and template markdown asset) across all skills with a link.
    3. Every link in the section resolves to a valid, existing file on disk.
    """
    if verbose:
        print("  [README] Checking Template Classes & Composables link completeness...")

    readme_file = root_dir / "README.md"
    if not readme_file.exists():
        result.add_fail("Missing root README.md file")
        return

    content = readme_file.read_text(encoding="utf-8")
    section_match = re.search(r"## Template Classes & Composables(.*?)(?=\n## |\Z)", content, re.DOTALL)
    if not section_match:
        result.add_fail("README.md: Missing '## Template Classes & Composables' section")
        return

    result.add_pass()

    section_text = section_match.group(1)
    link_pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    readme_links = link_pattern.findall(section_text)

    if not readme_links:
        result.add_fail("README.md: No links found in '## Template Classes & Composables' section")
        return

    readme_targets: Set[str] = set()
    for label, target in readme_links:
        target_path = target.split("#")[0].strip()
        if not target_path:
            continue
        readme_targets.add(target_path)

        resolved = (root_dir / target_path).resolve()
        if not resolved.exists():
            result.add_fail(
                f"Broken link in README.md [## Template Classes & Composables] -> '{target}' (resolved to {resolved})"
            )
        else:
            result.add_pass()

    # Find all template files across all skills
    skills = find_skill_directories(root_dir)
    template_files: List[Path] = []
    for skill_dir in skills:
        assets_dir = skill_dir / "assets"
        if assets_dir.is_dir():
            for md_file in assets_dir.glob("*.md"):
                if "template" in md_file.name.lower():
                    template_files.append(md_file)

    for tf in sorted(template_files):
        rel_path = str(tf.relative_to(root_dir))
        if rel_path not in readme_targets:
            result.add_fail(
                f"README.md [## Template Classes & Composables] is missing a link for template file: {rel_path}"
            )
        else:
            result.add_pass()


def find_project_root(root_dir: Path) -> Path:
    """Locate the Android project root containing settings.gradle.kts."""
    for parent in root_dir.parents:
        if (parent / "settings.gradle.kts").exists():
            return parent
    if (Path.cwd() / "settings.gradle.kts").exists():
        return Path.cwd()
    return root_dir.parents[2] if len(root_dir.parents) >= 3 else Path.cwd()


def verify_module_gradle_dependencies(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that all Feature, Core, and Hilt DI dependencies are added
    to each module's build.gradle.kts file across app, feature, and core modules.
    """
    if verbose:
        print("  [GRADLE] Checking build.gradle.kts dependencies across all modules...")

    search_dirs = [root_dir]
    proj_root = find_project_root(root_dir)
    if (proj_root / "settings.gradle.kts").exists() and proj_root not in search_dirs:
        search_dirs.append(proj_root)

    seen_files = set()
    for s_dir in search_dirs:
        for g_file in s_dir.rglob("build.gradle.kts"):
            if g_file in seen_files:
                continue
            seen_files.add(g_file)

            rel_path = str(g_file.relative_to(s_dir))
            if g_file == s_dir / "build.gradle.kts" or "build/" in rel_path or ".gradle/" in rel_path or ".artifacts" in rel_path:
                continue

            content = g_file.read_text(encoding="utf-8", errors="replace")

            # 1. App Module (app/build.gradle.kts)
            if g_file.parent.name == "app":
                if not (re.search(r'project\(\":feature:', content) or "projects.feature." in content):
                    result.add_fail(f"{rel_path}: Missing Feature module dependency (e.g. project(\":feature:...\"))")
                else:
                    result.add_pass()

                if not (re.search(r'project\(\":core:', content) or "projects.core." in content):
                    result.add_fail(f"{rel_path}: Missing Core module dependency (e.g. project(\":core:...\"))")
                else:
                    result.add_pass()

                if not ("hilt" in content and ("ksp" in content or "hilt.android" in content or "hilt.compiler" in content)):
                    result.add_fail(f"{rel_path}: Missing Hilt DI dependency or KSP compiler plugin")
                else:
                    result.add_pass()

            # 2. Feature UI Modules (e.g. feature/weather-list/build.gradle.kts)
            elif "feature/" in rel_path and not rel_path.endswith("-api/build.gradle.kts") and not rel_path.endswith("-data/build.gradle.kts"):
                if not (re.search(r'project\(\":feature:[^\"]+-api\"\)', content) or ("projects.feature." in content and "Api" in content)):
                    result.add_fail(f"{rel_path}: Missing Feature API dependency (e.g. projects.feature.*Api)")
                else:
                    result.add_pass()

                if not ("projects.core.ui" in content or "projects.core.designSystem" in content or 'project(":core:ui")' in content or 'project(":core:design-system")' in content):
                    result.add_fail(f"{rel_path}: Missing Core UI / Designsystem dependency")
                else:
                    result.add_pass()

                if not ("hilt" in content and ("hilt.android" in content or "hilt.compiler" in content or "hiltNavigationCompose" in content)):
                    result.add_fail(f"{rel_path}: Missing Hilt DI dependency")
                else:
                    result.add_pass()

            # 3. Feature Data Modules (e.g. feature/weather-data/build.gradle.kts)
            elif rel_path.endswith("-data/build.gradle.kts"):
                if not (re.search(r'project\(\":feature:[^\"]+-api\"\)', content) or ("projects.feature." in content and "Api" in content)):
                    result.add_fail(f"{rel_path}: Missing Feature API dependency (e.g. projects.feature.*Api)")
                else:
                    result.add_pass()

                if not ("projects.core.network" in content or "projects.core.database" in content or 'project(":core:network")' in content or 'project(":core:database")' in content):
                    result.add_fail(f"{rel_path}: Missing Core Network or Database dependency")
                else:
                    result.add_pass()

                if not ("hilt" in content and ("hilt.android" in content or "hilt.compiler" in content)):
                    result.add_fail(f"{rel_path}: Missing Hilt DI dependency")
                else:
                    result.add_pass()

        # 4. Feature API Modules (e.g. feature/weather-api/build.gradle.kts)
            elif rel_path.endswith("-api/build.gradle.kts"):
                if re.search(r'project\(\":feature:[^\"]+-data\"\)', content) or ("projects.feature." in content and "Data" in content):
                    result.add_fail(f"{rel_path}: Feature API module illegally depends on Data layer")
                else:
                    result.add_pass()

        # 5. Core Infrastructure Modules (e.g. core/network, core/database, core/outbox-dispatcher)
            elif rel_path.startswith("core/") and not rel_path.startswith("core/utils") and not rel_path.startswith("core/model") and not rel_path.startswith("core/design-system") and not rel_path.startswith("core/ui"):
                if not ("hilt" in content and ("hilt.android" in content or "hilt.compiler" in content)):
                    result.add_fail(f"{rel_path}: Missing Hilt DI dependency")
                else:
                    result.add_pass()


def verify_project_remote_datasource_endpoints(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that RemoteDataSource interface in the project only declares API endpoints that are actually
    consumed by at least one Repository or UseCase in the project (prohibiting copy-pasted dead template endpoints).
    """
    if verbose:
        print("  [REMOTE-DATASOURCE] Checking RemoteDataSource endpoints usage across project...")

    proj_root = find_project_root(root_dir)
    remote_ds_files = list(proj_root.rglob("RemoteDataSource.kt"))

    for r_file in remote_ds_files:
        if "build/" in str(r_file) or ".gradle/" in str(r_file) or "agents/skills" in str(r_file):
            continue

        rel_path = str(r_file.relative_to(proj_root))
        content = r_file.read_text(encoding="utf-8", errors="replace")

        # Parse declared interface methods: suspend fun <methodName>(
        declared_methods = re.findall(r"suspend\s+fun\s+([a-zA-Z0-9_]+)\s*\(", content)

        # Gather all project Kotlin source files excluding RemoteDataSource.kt and RetrofitRemoteDataSource.kt
        other_kt_files = [
            f for f in proj_root.rglob("*.kt")
            if "build/" not in str(f)
            and ".gradle/" not in str(f)
            and "agents/skills" not in str(f)
            and f.name not in ("RemoteDataSource.kt", "RetrofitRemoteDataSource.kt")
        ]

        all_other_code = "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in other_kt_files)

        for method in declared_methods:
            if re.search(r"\b" + re.escape(method) + r"\b", all_other_code):
                result.add_pass()
            else:
                result.add_fail(
                    f"Dead RemoteDataSource Endpoint Violation in {rel_path}: "
                    f"RemoteDataSource declares endpoint method '{method}()' which is never consumed by any Repository or UseCase in the project. "
                    "Remove unused template methods so RemoteDataSource contains only endpoints corresponding to real API calls."
                )


def verify_module_namespace_naming_conventions(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that all Android app and library modules (build.gradle.kts) declare a namespace following the naming convention:
    - Default / Greenfield fallback: 'com.example.fooapp' (app) and 'com.example.fooapp.<core|feature>.*' (libraries).
    - Company / App Derived: If app module exists (e.g. 'com.vrickey123.bobkt_weather'), all core and feature library modules
      must use namespaces under that root package domain (e.g., 'com.vrickey123.bobkt_weather.core.database', 'com.vrickey123.bobkt_weather.feature.weather.data').
    """
    if verbose:
        print("  [NAMESPACE] Checking module build.gradle.kts namespace naming conventions...")

    search_dirs = [root_dir]
    proj_root = find_project_root(root_dir)
    if (proj_root / "settings.gradle.kts").exists() and proj_root not in search_dirs:
        search_dirs.append(proj_root)

    # Detect base app package from app/build.gradle.kts if present
    base_app_package = "com.example.fooapp"
    for s_dir in search_dirs:
        app_gradle = s_dir / "app" / "build.gradle.kts"
        if app_gradle.exists():
            app_content = app_gradle.read_text(encoding="utf-8", errors="replace")
            ns_match = re.search(r'namespace\s*=\s*["\']([^"\']+)["\']', app_content)
            if ns_match:
                base_app_package = ns_match.group(1).strip()
                break

    seen_files = set()
    for s_dir in search_dirs:
        for g_file in s_dir.rglob("build.gradle.kts"):
            if g_file in seen_files:
                continue
            seen_files.add(g_file)

            rel_path = str(g_file.relative_to(s_dir))
            if g_file == s_dir / "build.gradle.kts" or "build/" in rel_path or ".gradle/" in rel_path or ".artifacts" in rel_path:
                continue

            content = g_file.read_text(encoding="utf-8", errors="replace")
            ns_match = re.search(r'namespace\s*=\s*["\']([^"\']+)["\']', content)

            if not ns_match:
                continue

            namespace = ns_match.group(1).strip()

            if not (namespace.startswith(base_app_package) or namespace.startswith("com.example.fooapp")):
                result.add_fail(
                    f"Namespace Naming Convention Violation in {rel_path}: "
                    f"Namespace '{namespace}' does not start with base app domain '{base_app_package}'. "
                    "Modules must use sub-namespaces under the root app package."
                )
            else:
                result.add_pass()


def verify_template_package_naming_conventions(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that all skill asset Template files declaring Kotlin package names
    use 'com.example.fooapp' as the starting root package (mirroring ':app' -> root,
    ':core:<module>' -> '<root>.core.<module>', ':feature:<name>' -> '<root>.feature.<name>').
    """
    if verbose:
        print("  [TEMPLATE-PACKAGES] Checking *Template*.md package declarations...")

    for skill_dir in find_skill_directories(root_dir):
        assets_dir = skill_dir / "assets"
        if not assets_dir.is_dir():
            continue
        for md_file in sorted(assets_dir.glob("*.md")):
            if "template" not in md_file.name.lower() and not md_file.name.endswith("Entity.md") and not md_file.name.endswith("Dao.md") and "UseCase" not in md_file.name:
                continue
            content = md_file.read_text(encoding="utf-8", errors="replace")
            rel_path = str(md_file.relative_to(root_dir))
            for pkg_match in re.finditer(r"^\s*package\s+([a-zA-Z0-9_.]+)", content, re.MULTILINE):
                pkg = pkg_match.group(1).strip()
                if pkg == "com.example.fooapp" or pkg.startswith("com.example.fooapp."):
                    result.add_pass()
                else:
                    result.add_fail(
                        f"Template Package Naming Violation in {rel_path}: "
                        f"Package '{pkg}' does not start with 'com.example.fooapp'."
                    )


def verify_core_ui_component_previews(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that all Composable functions in core/ui/ have dedicated @Preview annotations.
    """
    if verbose:
        print("  [CORE-UI] Checking core/ui component @Preview annotations...")

    proj_root = find_project_root(root_dir)
    for comp_file in proj_root.rglob("core/ui/src/main/kotlin/**/*.kt"):
        if "build/" in str(comp_file) or ".gradle/" in str(comp_file):
            continue
        comp_code = comp_file.read_text(encoding="utf-8", errors="replace")
        rel_comp = str(comp_file.relative_to(proj_root))

        if "@Composable" in comp_code:
            if "@Preview" not in comp_code:
                result.add_fail(f"{rel_comp}: Composable in core/ui is missing a dedicated @Preview annotation.")
            else:
                result.add_pass()


def verify_repository_error_modeling(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that Repositories adhere to the error modeling invariants:
    1. No e.printStackTrace() or println(e).
    2. One-shot suspend functions (refresh, performAction) return Result<T, E> and concrete
       implementations explicitly return Result.Success or Result.Error.
    3. Flow functions (observe) emit Result<T, E> and concrete implementations include
       .catch { emit(Result.Error(...)) }.
    """
    if verbose:
        print("  [REPOSITORY-ERRORS] Checking repository error modeling invariants...")

    proj_root = find_project_root(root_dir)

    project_repo_files = [
        f for f in proj_root.rglob("*Repository*.kt")
        if "build/" not in str(f) and ".gradle/" not in str(f) and "agents/skills" not in str(f)
    ]
    template_repo_files = list(root_dir.rglob("data-repository/assets/*Repository*.md"))
    repo_files = project_repo_files + template_repo_files

    for repo_file in repo_files:
        rel_path = str(repo_file.relative_to(proj_root))
        content = repo_file.read_text(encoding="utf-8", errors="replace")
        is_test_file = repo_file.name.endswith("Test.kt")

        # 1. No silent error swallowing
        if "printStackTrace()" in content or "println(e)" in content:
            result.add_fail(
                f"Repository Error Violation in {rel_path}: Found 'printStackTrace()' or 'println(e)'. "
                "Repositories must explicitly return or emit Result.Error instead of swallowing exceptions."
            )
            continue

        # 2. Return types and concrete Result handling check
        if not is_test_file and ("interface " in content or "class " in content):
            # Look for refresh / performAction signatures
            suspend_matches = list(re.finditer(r"suspend\s+fun\s+(?:refresh\w*|performAction)\s*\([^)]*\)\s*:\s*([^\s{=]+)", content))
            for suspend_match in suspend_matches:
                return_type = suspend_match.group(1)
                if "Result" not in return_type:
                    result.add_fail(
                        f"Repository Error Violation in {rel_path}: One-shot suspend function returns '{return_type}' instead of 'Result<T, E>'."
                    )

            # Concrete repository implementations must explicitly return Result.Success / Result.Error
            if re.search(r"\bclass\s+OfflineFirst\w*Repository\b", content) and suspend_matches:
                if "Result.Success" not in content and "Result.Error" not in content:
                    result.add_fail(
                        f"Repository Error Violation in {rel_path}: Concrete repository must explicitly return Result.Success or Result.Error."
                    )

            # Look for observe signatures
            for flow_match in re.finditer(r"fun\s+observe\w*\s*\([^)]*\)\s*:\s*Flow<([^>]+(?:<[^>]+>)*)>", content):
                emitted_type = flow_match.group(1)
                if "Result" not in emitted_type:
                    result.add_fail(
                        f"Repository Error Violation in {rel_path}: Flow function emits '{emitted_type}' instead of 'Result<T, E>'."
                    )

            # Concrete Flow observers must catch errors and emit Result.Error
            if re.search(r"\bclass\s+OfflineFirst\w*Repository\b", content) and "Flow<Result" in content:
                if "catch" not in content or "emit(Result.Error" not in content:
                    result.add_fail(
                        f"Repository Error Violation in {rel_path}: Flow observer missing '.catch { emit(Result.Error(...)) }' block for downstream safety."
                    )

        result.add_pass()


def verify_domain_usecase_isolation(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that Domain UseCases maintain strict data mapping isolation:
    1. Scan all files containing 'UseCase' (project source and skill templates).
    2. Fail if any UseCase imports or references Network* DTOs, *Entity classes,
       or calls .toDomain() / .toEntity() / .toEntities() mapping functions.
    """
    if verbose:
        print("  [USECASE-ISOLATION] Checking Domain UseCase mapping isolation invariants...")

    proj_root = find_project_root(root_dir)
    project_usecase_files = [
        f for f in proj_root.rglob("*UseCase*.kt")
        if "build/" not in str(f) and ".gradle/" not in str(f) and "agents/skills" not in str(f)
    ]
    template_usecase_files = list(root_dir.rglob("domain-usecase/assets/*UseCase*.md"))

    for uc_file in project_usecase_files + template_usecase_files:
        if uc_file.name.endswith("Test.kt"):
            continue

        rel_path = str(uc_file.relative_to(proj_root))
        content = uc_file.read_text(encoding="utf-8", errors="replace")

        network_dto_match = re.search(r"\bNetwork[A-Z][a-zA-Z0-9_]*\b", content)
        entity_match = re.search(r"\b[A-Z][a-zA-Z0-9_]*Entity\b", content)
        mapper_call_match = re.search(r"\.(toDomain|toEntity|toEntities)\s*\(", content)

        if network_dto_match:
            result.add_fail(
                f"Domain UseCase Isolation Violation in {rel_path}: "
                f"References Network DTO '{network_dto_match.group(0)}'. UseCases must never import or map Network DTOs."
            )
        elif entity_match:
            result.add_fail(
                f"Domain UseCase Isolation Violation in {rel_path}: "
                f"References Room Entity '{entity_match.group(0)}'. UseCases must never import or map Room Entities."
            )
        elif mapper_call_match:
            result.add_fail(
                f"Domain UseCase Isolation Violation in {rel_path}: "
                f"Calls data mapper '{mapper_call_match.group(0)}'. All data mapping happens exclusively inside the Repository."
            )
        else:
            result.add_pass()


def verify_viewmodel_uistate_test_coverage(root_dir: Path, result: VerificationResult, verbose: bool = False):
    """
    Verify that all ViewModel test suites (*ViewModelTest.kt) test cases cover every UiState variant
    (Loading, Success, and Error).
    """
    if verbose:
        print("  [VIEWMODEL-TEST] Checking ViewModelTest UiState coverage (Loading, Success, Error)...")

    proj_root = find_project_root(root_dir)
    vm_test_files = list(proj_root.rglob("*ViewModelTest.kt"))

    for vm_file in vm_test_files:
        if "build/" in str(vm_file) or ".gradle/" in str(vm_file) or "agents/skills" in str(vm_file):
            continue

        rel_path = str(vm_file.relative_to(proj_root))
        content = vm_file.read_text(encoding="utf-8", errors="replace")

        has_loading_case = bool(re.search(r"Loading|initial", content, re.IGNORECASE))
        has_success_case = bool(re.search(r"Success|forecast|items", content, re.IGNORECASE))
        has_error_case = bool(re.search(r"Error|Exception|failure", content, re.IGNORECASE))

        if not (has_loading_case and has_success_case and has_error_case):
            missing_states = []
            if not has_loading_case: missing_states.append("Loading")
            if not has_success_case: missing_states.append("Success")
            if not has_error_case: missing_states.append("Error")

            result.add_fail(
                f"ViewModel UiState Test Coverage Violation in {rel_path}: "
                f"Test suite is missing test cases for UiState variant(s): {', '.join(missing_states)}. "
                "ViewModel tests must cover Loading, Success, and Error state transitions."
            )
        else:
            result.add_pass()


def main():
    parser = argparse.ArgumentParser(
        description="Comprehensive Skill Assertion Testing & Automated Verification"
    )
    parser.add_argument("--all", action="store_true", default=True, help="Run all verification suites")
    parser.add_argument("--spec", action="store_true", help="Check agentskills.io specification compliance")
    parser.add_argument("--links", action="store_true", help="Verify relative markdown link integrity")
    parser.add_argument("--syntax", action="store_true", help="Validate Kotlin syntax and brace balancing")
    parser.add_argument("--rules", action="store_true", help="Assert 5-layer test pyramid and Clean Architecture rules")
    parser.add_argument("--scenarios", action="store_true", help="Verify Microsoft testing scenarios & acceptance criteria")
    parser.add_argument("--prompts", action="store_true", help="Verify prompt scaffolding patterns across PROMPT.md, assets, and scenarios")
    parser.add_argument("--readme", action="store_true", help="Verify README.md Template Classes & Composables lists all templates with links")
    parser.add_argument("--gradle", action="store_true", help="Verify build.gradle.kts module dependencies for Feature, Core, and Hilt DI")
    parser.add_argument("--skill", type=str, help="Target specific skill directory")
    parser.add_argument("--verbose", action="store_true", help="Verbose execution logging")

    args = parser.parse_args()

    # Determine workspace root (parent of script or current directory)
    script_dir = Path(__file__).resolve().parent
    workspace_root = script_dir.parents[1] if script_dir.name == "scripts" else Path.cwd()

    print(f"{BOLD}========================================================================{RESET}")
    print(f"{BOLD}  BOBKT-COMPOSE-AGENT-SKILLS: AUTOMATED ASSERTION & VERIFICATION SUITE{RESET}")
    print(f"{BOLD}========================================================================{RESET}")
    print(f"Workspace Root: {workspace_root}")

    start_time = time.time()
    skills = find_skill_directories(workspace_root)

    if args.skill:
        skills = [s for s in skills if s.name == args.skill]
        if not skills:
            print(f"{RED}Error: Skill '{args.skill}' not found!{RESET}")
            sys.exit(1)

    print(f"Found {len(skills)} active skill modules.\n")

    run_all = args.all and not (args.spec or args.links or args.syntax or args.rules or args.scenarios or args.prompts or args.readme or args.gradle)

    result = VerificationResult()

    for skill in skills:
        if args.verbose:
            print(f"{BLUE}Checking skill: {skill.name}{RESET}")

        if run_all or args.spec:
            verify_agentskills_spec(skill, result, args.verbose)

        if run_all or args.links:
            verify_link_integrity(workspace_root, skill, result, args.verbose)

        if run_all or args.syntax:
            verify_kotlin_syntax(workspace_root, skill, result, args.verbose)

        if run_all or args.rules:
            verify_architectural_rules(workspace_root, skill, result, args.verbose)

        if run_all or args.scenarios:
            verify_test_scenarios(workspace_root, skill, result, args.verbose)

    if run_all or args.scenarios or args.prompts:
        if args.verbose:
            print(f"{BLUE}Checking prompt scaffolding pattern consistency...{RESET}")
        verify_prompt_scaffolding_patterns(workspace_root, result, args.verbose)

    if run_all or args.readme or (args.links and not args.skill):
        if args.verbose:
            print(f"{BLUE}Checking root README.md template links...{RESET}")
        verify_readme_templates(workspace_root, result, args.verbose)

    if run_all or args.rules or args.gradle:
        verify_repository_error_modeling(workspace_root, result, args.verbose)
        verify_domain_usecase_isolation(workspace_root, result, args.verbose)
        verify_template_package_naming_conventions(workspace_root, result, args.verbose)

    if run_all or args.gradle:
        if args.verbose:
            print(f"{BLUE}Checking build.gradle.kts module dependencies & namespace conventions...{RESET}")
        verify_module_gradle_dependencies(workspace_root, result, args.verbose)
        verify_project_remote_datasource_endpoints(workspace_root, result, args.verbose)
        verify_module_namespace_naming_conventions(workspace_root, result, args.verbose)
        verify_core_ui_component_previews(workspace_root, result, args.verbose)
        verify_viewmodel_uistate_test_coverage(workspace_root, result, args.verbose)

    duration = time.time() - start_time

    # Output results
    print(f"\n{BOLD}------------------------------------------------------------------------{RESET}")
    print(f"{BOLD}VERIFICATION SUMMARY REPORT{RESET}")
    print(f"{BOLD}------------------------------------------------------------------------{RESET}")
    print(f"Total Skills Inspected:  {len(skills)}")
    print(f"Passed Assertions:       {GREEN}{result.passed}{RESET}")
    print(f"Failed Assertions:       {RED if result.failed > 0 else GREEN}{result.failed}{RESET}")
    print(f"Warnings:                {YELLOW if result.warnings > 0 else GREEN}{result.warnings}{RESET}")
    print(f"Execution Duration:      {duration:.3f} seconds\n")

    if result.warning_messages:
        print(f"{YELLOW}{BOLD}Warnings:{RESET}")
        for w in result.warning_messages:
            print(f"  {YELLOW}⚠ {w}{RESET}")
        print()

    if result.errors:
        print(f"{RED}{BOLD}Failures / Invariant Violations:{RESET}")
        for err in result.errors:
            print(f"  {RED}✖ {err}{RESET}")
        print(f"\n{RED}{BOLD}VERIFICATION SUITE FAILED with {result.failed} error(s).{RESET}")
        sys.exit(1)
    else:
        print(f"{GREEN}{BOLD}✔ ALL ASSERTIONS PASSED! 5-Layer Test Pyramid, agentskills.io, & Microsoft Testing Skills compliant.{RESET}")
        sys.exit(0)


if __name__ == "__main__":
    main()

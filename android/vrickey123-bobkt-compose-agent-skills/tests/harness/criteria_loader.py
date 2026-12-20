#!/usr/bin/env python3
"""
criteria_loader.py - Parser for acceptance-criteria.md files.

Adopts Microsoft's testing skills specification:
https://github.com/microsoft/skills/blob/main/tests/scenarios/azure-ai-agents-persistent-java/acceptance-criteria.md
"""

import re
from pathlib import Path
from typing import List, Tuple

from tests.harness.models import AcceptanceCriteria


class AcceptanceCriteriaLoader:
    """Parses acceptance-criteria.md into structured rules."""

    @staticmethod
    def load_from_file(file_path: Path) -> AcceptanceCriteria:
        """Loads and parses an acceptance-criteria.md file."""
        if not file_path.exists():
            raise FileNotFoundError(f"Acceptance criteria file not found: {file_path}")

        raw_content = file_path.read_text(encoding="utf-8")
        skill_name = file_path.parent.name

        criteria = AcceptanceCriteria(
            skill_name=skill_name,
            raw_markdown=raw_content,
        )

        blocks = AcceptanceCriteriaLoader._extract_annotated_blocks(raw_content)

        for heading, is_positive, is_import_section, code_text in blocks:
            lines = [line.strip() for line in code_text.splitlines() if line.strip() and not line.strip().startswith("//")]
            for line in lines:
                if line.startswith("import "):
                    if is_positive:
                        if line not in criteria.correct_imports:
                            criteria.correct_imports.append(line)
                    else:
                        if line not in criteria.forbidden_imports:
                            criteria.forbidden_imports.append(line)
                elif not is_import_section:
                    # Non-import section pattern
                    if len(line) > 3 and line not in ("{", "}", "(", ")"):
                        if is_positive:
                            if line not in criteria.correct_patterns:
                                criteria.correct_patterns.append(line)
                        else:
                            if line not in criteria.forbidden_patterns:
                                criteria.forbidden_patterns.append(line)

        return criteria

    @staticmethod
    def _extract_annotated_blocks(content: str) -> List[Tuple[str, bool, bool, str]]:
        """
        Extract code blocks annotated with ✅ CORRECT or ❌ INCORRECT.
        Returns tuples: (heading, is_positive, is_import_section, code_block_content)
        """
        results = []
        lines = content.splitlines()

        current_heading = ""
        current_section = ""
        in_block = False
        block_lines = []
        is_positive = True
        is_import_section = False

        for line in lines:
            line_str = line.strip()

            # Track section headers (## 1. Correct Import Patterns)
            if line_str.startswith("## "):
                current_section = line_str
                is_import_section = "import" in line_str.lower()

            # Track subheadings with annotations
            if line_str.startswith("### ") or line_str.startswith("#### "):
                current_heading = line_str
                # Check negative FIRST to avoid "CORRECT" matching within "INCORRECT"
                if "❌" in line_str or "INCORRECT" in line_str.upper() or "ANTI-PATTERN" in line_str.upper() or "ERRORS" in line_str.upper():
                    is_positive = False
                elif "✅" in line_str or "CORRECT" in line_str.upper():
                    is_positive = True

            # Track code fence start/stop
            if line_str.startswith("```"):
                if in_block:
                    results.append((
                        current_heading,
                        is_positive,
                        is_import_section,
                        "\n".join(block_lines)
                    ))
                    in_block = False
                    block_lines = []
                else:
                    in_block = True
                    block_lines = []
            elif in_block:
                block_lines.append(line)

        return results

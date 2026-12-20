#!/usr/bin/env python3
"""
evaluator.py - Validates generated Kotlin code against acceptance criteria and scenarios.

Evaluates:
- Positive patterns (required imports, signatures, annotations, methods)
- Negative patterns (forbidden imports, anti-patterns, deprecated calls)
- Scoring calculations (0-100%) and pass/fail determination.
"""

import re
from typing import List, Optional, Tuple

from tests.harness.models import AcceptanceCriteria, Scenario, ScenarioEvaluation


class CodeEvaluator:
    """Evaluates Kotlin source code against acceptance criteria and scenario patterns."""

    @staticmethod
    def evaluate(
        code: str,
        scenario: Scenario,
        criteria: Optional[AcceptanceCriteria] = None
    ) -> ScenarioEvaluation:
        """Evaluates source code against a scenario and optional global skill acceptance criteria."""
        matched_expected: List[str] = []
        missing_expected: List[str] = []
        matched_forbidden: List[str] = []

        # 1. Evaluate scenario expected patterns
        for pattern in scenario.expected_patterns:
            if CodeEvaluator._match_pattern(code, pattern):
                matched_expected.append(pattern)
            else:
                missing_expected.append(pattern)

        # 2. Evaluate scenario forbidden patterns
        for pattern in scenario.forbidden_patterns:
            if CodeEvaluator._match_pattern(code, pattern):
                matched_forbidden.append(pattern)

        # 3. If acceptance criteria provided, evaluate forbidden imports
        if criteria:
            for forbidden_import in criteria.forbidden_imports:
                # Match exact import line (e.g. "import androidx.work.Worker" but not "WorkerParameters")
                escaped = re.escape(forbidden_import).replace(r"\*", r".*")
                import_pattern = r"^\s*" + escaped + r"\s*(?:;.*)?$"
                if re.search(import_pattern, code, re.MULTILINE):
                    if forbidden_import not in matched_forbidden:
                        matched_forbidden.append(f"Forbidden import: {forbidden_import}")

        # 4. Compute score
        total_expected = len(scenario.expected_patterns)
        if total_expected > 0:
            expected_ratio = len(matched_expected) / total_expected
        else:
            expected_ratio = 1.0

        base_score = expected_ratio * 100.0

        # Each forbidden match imposes a 25 point penalty
        penalty = len(matched_forbidden) * 25.0
        final_score = max(0.0, min(100.0, base_score - penalty))

        # Pass requires 100% of expected patterns matched AND 0 forbidden violations
        passed = (len(missing_expected) == 0) and (len(matched_forbidden) == 0)

        # 5. Build feedback summary
        feedback = CodeEvaluator._build_feedback(missing_expected, matched_forbidden)

        return ScenarioEvaluation(
            scenario_name=scenario.name,
            passed=passed,
            score=round(final_score, 1),
            matched_expected=matched_expected,
            missing_expected=missing_expected,
            matched_forbidden=matched_forbidden,
            feedback=feedback,
            generated_code=code,
        )

    @staticmethod
    def _match_pattern(code: str, pattern: str) -> bool:
        """Matches a pattern against code using regex or substring match."""
        # Try as regex first
        try:
            if re.search(pattern, code, re.MULTILINE):
                return True
        except re.error:
            pass

        # Fallback to plain substring match
        return pattern in code

    @staticmethod
    def _build_feedback(missing: List[str], forbidden: List[str]) -> str:
        """Generates concise critique for feedback builder and Ralph loop."""
        lines = []
        if missing:
            lines.append("Missing expected patterns:")
            for m in missing:
                lines.append(f"  - [ ] Required: {m}")
        if forbidden:
            lines.append("Violated forbidden anti-patterns:")
            for f in forbidden:
                lines.append(f"  - [!] Prohibited: {f}")
        return "\n".join(lines)

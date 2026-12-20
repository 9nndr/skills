#!/usr/bin/env python3
"""
feedback_builder.py - Constructs actionable feedback prompts for iterative refinement.

Used by the Ralph Loop to guide LLMs and coding agents when generated code
fails to satisfy acceptance criteria.
"""

from typing import List
from tests.harness.models import ScenarioEvaluation


class FeedbackBuilder:
    """Builds structured prompt critique from evaluation failures."""

    @staticmethod
    def build_refinement_prompt(
        original_prompt: str,
        evaluation: ScenarioEvaluation,
        iteration: int
    ) -> str:
        """Constructs an LLM refinement prompt specifying missing patterns and violations."""
        lines = [
            f"### Refinement Feedback (Iteration {iteration} - Score: {evaluation.score}/100)",
            "",
            "The previously generated Kotlin code failed verification criteria. Please revise the implementation to address the issues below.",
            "",
        ]

        if evaluation.missing_expected:
            lines.append("#### Required Patterns to Include:")
            for p in evaluation.missing_expected:
                lines.append(f"- **Required**: `{p}`")
            lines.append("")

        if evaluation.matched_forbidden:
            lines.append("#### Forbidden Anti-Patterns to Remove:")
            for f in evaluation.matched_forbidden:
                lines.append(f"- **Forbidden**: `{f}`")
            lines.append("")

        lines.extend([
            "#### Original Task Instructions:",
            original_prompt,
            "",
            "Provide the complete, updated Kotlin implementation satisfying all criteria without omitted code or placeholders."
        ])

        return "\n".join(lines)

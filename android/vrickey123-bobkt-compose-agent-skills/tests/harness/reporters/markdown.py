#!/usr/bin/env python3
"""
markdown.py - Markdown report generator for Skill Evaluation Test Harness.
"""

from pathlib import Path
from typing import List
from tests.harness.models import SkillEvaluationReport


class MarkdownReporter:
    """Generates GitHub-flavored markdown reports of skill evaluations."""

    @staticmethod
    def generate_report(reports: List[SkillEvaluationReport]) -> str:
        """Generates a complete markdown report from evaluation results."""
        lines = [
            "# Skill Evaluation Test Harness Report",
            "",
            "> Automated evaluation results against Microsoft Testing Skills acceptance criteria.",
            "",
            "## Summary Metrics",
            "",
        ]

        total_scenarios = sum(r.total_scenarios for r in reports)
        total_passed = sum(r.passed_scenarios for r in reports)
        avg_score = (sum(r.overall_score for r in reports) / len(reports)) if reports else 0.0

        lines.extend([
            f"- **Total Skills Evaluated**: {len(reports)}",
            f"- **Total Scenarios**: {total_scenarios}",
            f"- **Passed Scenarios**: {total_passed} / {total_scenarios} ({(total_passed / total_scenarios * 100) if total_scenarios else 0:.1f}%)",
            f"- **Mean Quality Score**: {avg_score:.1f}%",
            "",
            "## Skill Results",
            "",
            "| Skill | Scenarios Passed | Quality Score | Status |",
            "| :--- | :---: | :---: | :---: |",
        ])

        for r in reports:
            status = "✅ PASS" if r.passed_scenarios == r.total_scenarios else "❌ FAIL"
            lines.append(f"| `{r.skill_name}` | {r.passed_scenarios}/{r.total_scenarios} | {r.overall_score:.1f}% | {status} |")

        lines.extend(["", "## Detailed Scenario Breakdown", ""])

        for r in reports:
            lines.extend([
                f"### `{r.skill_name}`",
                "",
                "| Scenario | Score | Status | Expected Matches | Forbidden Violations |",
                "| :--- | :---: | :---: | :--- | :--- |",
            ])

            for s in r.scenario_results:
                status = "✅" if s.passed else "❌"
                matched_count = f"{len(s.matched_expected)}/{len(s.matched_expected) + len(s.missing_expected)}"
                violations_count = str(len(s.matched_forbidden))
                lines.append(f"| `{s.scenario_name}` | {s.score:.1f}% | {status} | {matched_count} | {violations_count} |")

            if r.ralph_results:
                lines.extend([
                    "",
                    "#### Ralph Iterative Refinement Progression",
                    "",
                    "| Scenario | Iterations | Converged | Stop Reason |",
                    "| :--- | :---: | :---: | :--- |",
                ])
                for rl in r.ralph_results:
                    conv = "Yes" if rl.converged else "No"
                    lines.append(f"| `{rl.scenario_name}` | {len(rl.iterations)} | {conv} | {rl.reason} |")

            lines.append("")

        return "\n".join(lines)

    @staticmethod
    def write_report_to_file(reports: List[SkillEvaluationReport], output_path: Path):
        """Writes markdown report to the specified file path."""
        content = MarkdownReporter.generate_report(reports)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

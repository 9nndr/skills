#!/usr/bin/env python3
"""
runner.py - Main CLI Test Runner for Skill Evaluation Harness.

Usage:
    python3 tests/harness/runner.py [SKILL] [OPTIONS]
    python3 tests/harness/runner.py --list
    python3 tests/harness/runner.py arch-testing-strategies --mock --verbose
    python3 tests/harness/runner.py --all --mock
    python3 tests/harness/runner.py ui-viewmodel --mock --ralph --threshold 85
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Ensure repository root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import yaml

from tests.harness.criteria_loader import AcceptanceCriteriaLoader
from tests.harness.evaluator import CodeEvaluator
from tests.harness.ralph_loop import RalphLoopController
from tests.harness.reporters.console import ConsoleReporter
from tests.harness.reporters.markdown import MarkdownReporter
from tests.harness.models import (
    AcceptanceCriteria,
    RalphLoopResult,
    Scenario,
    ScenarioConfig,
    ScenarioEvaluation,
    SkillEvaluationReport,
)


def find_scenarios_root() -> Path:
    """Locate tests/scenarios directory relative to this file."""
    base = Path(__file__).resolve().parent.parent / "scenarios"
    return base


def list_available_skills(scenarios_root: Path) -> List[str]:
    """List names of all skills with defined test scenarios."""
    if not scenarios_root.exists():
        return []
    skills = []
    for item in sorted(scenarios_root.iterdir()):
        if item.is_dir() and (item / "scenarios.yaml").exists():
            skills.append(item.name)
    return skills


def load_scenarios_for_skill(skill_dir: Path) -> List[Scenario]:
    """Parse scenarios.yaml for a given skill."""
    scenario_file = skill_dir / "scenarios.yaml"
    if not scenario_file.exists():
        return []

    with open(scenario_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    scenarios = []
    for raw in data.get("scenarios", []):
        scenarios.append(Scenario(
            name=raw.get("name", "unnamed_scenario"),
            prompt=raw.get("prompt", "").strip(),
            expected_patterns=raw.get("expected_patterns", []),
            forbidden_patterns=raw.get("forbidden_patterns", []),
            tags=raw.get("tags", []),
            mock_response=raw.get("mock_response", "").strip()
        ))
    return scenarios


def evaluate_skill(
    skill_name: str,
    scenarios_root: Path,
    use_mock: bool = True,
    enable_ralph: bool = False,
    max_iterations: int = 5,
    threshold: float = 85.0,
    verbose: bool = False,
) -> SkillEvaluationReport:
    """Runs evaluation for all scenarios in a skill."""
    skill_dir = scenarios_root / skill_name
    if not skill_dir.exists():
        raise FileNotFoundError(f"Scenario directory not found for skill: {skill_name}")

    # 1. Load acceptance criteria if present
    criteria_file = skill_dir / "acceptance-criteria.md"
    criteria: Optional[AcceptanceCriteria] = None
    if criteria_file.exists():
        criteria = AcceptanceCriteriaLoader.load_from_file(criteria_file)

    # 2. Load scenarios
    scenarios = load_scenarios_for_skill(skill_dir)
    if not scenarios:
        raise ValueError(f"No scenarios found in {skill_dir / 'scenarios.yaml'}")

    scenario_results: List[ScenarioEvaluation] = []
    ralph_results: Optional[List[RalphLoopResult]] = [] if enable_ralph else None

    # 3. Evaluate each scenario
    for scenario in scenarios:
        if enable_ralph:
            # Ralph loop iterative evaluation
            ralph_controller = RalphLoopController(max_iterations=max_iterations, threshold=threshold)

            # In mock mode, generator delivers scenario's mock_response
            def mock_gen(prompt: str) -> str:
                return scenario.mock_response

            loop_res = ralph_controller.run(scenario, criteria, mock_gen)
            if ralph_results is not None:
                ralph_results.append(loop_res)

            # Final iteration evaluation outcome
            final_eval = CodeEvaluator.evaluate(scenario.mock_response, scenario, criteria)
            scenario_results.append(final_eval)
        else:
            # Single-pass evaluation
            eval_res = CodeEvaluator.evaluate(scenario.mock_response, scenario, criteria)
            scenario_results.append(eval_res)

    total = len(scenario_results)
    passed = sum(1 for s in scenario_results if s.passed)
    overall_score = (sum(s.score for s in scenario_results) / total) if total > 0 else 0.0

    return SkillEvaluationReport(
        skill_name=skill_name,
        total_scenarios=total,
        passed_scenarios=passed,
        overall_score=round(overall_score, 1),
        scenario_results=scenario_results,
        ralph_results=ralph_results,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Microsoft Skills Testing Workflow - Skill Evaluation Test Harness"
    )
    parser.add_argument("skill", nargs="?", default=None, help="Name of skill to evaluate")
    parser.add_argument("--list", action="store_true", help="List all available skills with test scenarios")
    parser.add_argument("--all", action="store_true", help="Run evaluation across all skills with scenarios")
    parser.add_argument("--mock", action="store_true", default=True, help="Run evaluation using mock responses")
    parser.add_argument("--ralph", action="store_true", help="Enable Ralph iterative improvement loop")
    parser.add_argument("--max-iterations", type=int, default=5, help="Maximum Ralph iterations (default: 5)")
    parser.add_argument("--threshold", type=float, default=85.0, help="Acceptance threshold (default: 85.0)")
    parser.add_argument("--output", choices=["console", "markdown", "json"], default="console", help="Output format")
    parser.add_argument("--output-file", type=str, default=None, help="Path to write output report")
    parser.add_argument("--verbose", action="store_true", help="Verbose diagnostics output")

    args = parser.parse_args()
    scenarios_root = find_scenarios_root()

    if args.list:
        skills = list_available_skills(scenarios_root)
        print(f"\nAvailable Skills with Test Scenarios ({len(skills)} found):")
        for s in skills:
            scenarios = load_scenarios_for_skill(scenarios_root / s)
            print(f"  - {s:<36} ({len(scenarios)} scenarios)")
        print()
        sys.exit(0)

    target_skills: List[str] = []
    if args.all:
        target_skills = list_available_skills(scenarios_root)
        if not target_skills:
            print(f"No skills found with scenarios in {scenarios_root}")
            sys.exit(1)
    elif args.skill:
        target_skills = [args.skill]
    else:
        parser.print_help()
        sys.exit(1)

    reports: List[SkillEvaluationReport] = []
    has_failure = False

    for s_name in target_skills:
        try:
            report = evaluate_skill(
                skill_name=s_name,
                scenarios_root=scenarios_root,
                use_mock=args.mock,
                enable_ralph=args.ralph,
                max_iterations=args.max_iterations,
                threshold=args.threshold,
                verbose=args.verbose,
            )
            reports.append(report)
            if report.passed_scenarios < report.total_scenarios or report.overall_score < args.threshold:
                has_failure = True
        except Exception as e:
            print(f"Error evaluating skill {s_name}: {e}")
            has_failure = True

    # Output formatting
    if args.output == "console":
        for r in reports:
            ConsoleReporter.print_skill_report(r, verbose=args.verbose)
        if len(reports) > 1:
            ConsoleReporter.print_suite_summary(reports)

    elif args.output == "markdown":
        md_content = MarkdownReporter.generate_report(reports)
        if args.output_file:
            out_path = Path(args.output_file)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(md_content, encoding="utf-8")
            print(f"Markdown report written to: {args.output_file}")
        else:
            print(md_content)

    elif args.output == "json":
        data = [
            {
                "skill_name": r.skill_name,
                "total_scenarios": r.total_scenarios,
                "passed_scenarios": r.passed_scenarios,
                "overall_score": r.overall_score,
                "scenarios": [
                    {
                        "name": s.scenario_name,
                        "passed": s.passed,
                        "score": s.score,
                        "matched_expected": s.matched_expected,
                        "missing_expected": s.missing_expected,
                        "matched_forbidden": s.matched_forbidden,
                    }
                    for s in r.scenario_results
                ]
            }
            for r in reports
        ]
        json_str = json.dumps(data, indent=2)
        if args.output_file:
            out_path = Path(args.output_file)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json_str, encoding="utf-8")
            print(f"JSON report written to: {args.output_file}")
        else:
            print(json_str)

    sys.exit(1 if has_failure else 0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
console.py - Pretty ANSI console reporter for Skill Evaluation Test Harness.
"""

from typing import List
from tests.harness.models import SkillEvaluationReport

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


class ConsoleReporter:
    """Renders evaluation reports to the terminal."""

    @staticmethod
    def print_skill_report(report: SkillEvaluationReport, verbose: bool = False):
        """Prints formatted console report for a single skill evaluation."""
        print(f"\n{BOLD}{CYAN}{'=' * 76}{RESET}")
        print(f"{BOLD}SKILL EVALUATION: {report.skill_name.upper()}{RESET}")
        print(f"{CYAN}{'=' * 76}{RESET}")

        for res in report.scenario_results:
            status_badge = f"{GREEN}✔ PASS{RESET}" if res.passed else f"{RED}✖ FAIL{RESET}"
            score_color = GREEN if res.score >= 85.0 else (YELLOW if res.score >= 60.0 else RED)
            score_str = f"{score_color}{res.score:5.1f}%{RESET}"

            print(f"  [{status_badge}] {BOLD}{res.scenario_name:<36}{RESET} Score: {score_str}")

            if verbose or not res.passed:
                if res.missing_expected:
                    for m in res.missing_expected:
                        print(f"         {YELLOW}Missing Expected:{RESET} {m}")
                if res.matched_forbidden:
                    for f in res.matched_forbidden:
                        print(f"         {RED}Forbidden Violation:{RESET} {f}")

        # Ralph loop iterations if present
        if report.ralph_results:
            print(f"\n  {BOLD}Ralph Loop Convergence:{RESET}")
            for r in report.ralph_results:
                progression = " ➔ ".join([f"Iter {it.iteration}: {it.score:.0f}%" for it in r.iterations])
                conv_badge = f"{GREEN}CONVERGED{RESET}" if r.converged else f"{YELLOW}STOPPED{RESET}"
                print(f"    - {r.scenario_name}: [{conv_badge}] {progression} ({r.reason})")

        # Summary line
        overall_color = GREEN if report.overall_score >= 85.0 else (YELLOW if report.overall_score >= 60.0 else RED)
        pass_ratio = f"{report.passed_scenarios}/{report.total_scenarios}"
        print(f"\n  {BOLD}Summary:{RESET} Scenarios Passed: {pass_ratio} | Overall Quality: {overall_color}{report.overall_score:.1f}%{RESET}")
        print(f"{CYAN}{'-' * 76}{RESET}")

    @staticmethod
    def print_suite_summary(reports: List[SkillEvaluationReport]):
        """Prints aggregated summary for multi-skill test runs."""
        print(f"\n{BOLD}{GREEN}{'=' * 76}{RESET}")
        print(f"{BOLD}MICROSOFT SKILLS HARNESS: SUITE EVALUATION SUMMARY{RESET}")
        print(f"{GREEN}{'=' * 76}{RESET}")

        total_scenarios = sum(r.total_scenarios for r in reports)
        total_passed = sum(r.passed_scenarios for r in reports)
        avg_score = (sum(r.overall_score for r in reports) / len(reports)) if reports else 0.0

        for r in reports:
            badge = f"{GREEN}PASS{RESET}" if r.passed_scenarios == r.total_scenarios else f"{RED}FAIL{RESET}"
            score_col = GREEN if r.overall_score >= 85.0 else RED
            print(f"  [{badge}] {r.skill_name:<40} {r.passed_scenarios}/{r.total_scenarios} passed  {score_col}{r.overall_score:5.1f}%{RESET}")

        print(f"\n{BOLD}Total Skills Tested:{RESET}     {len(reports)}")
        print(f"{BOLD}Total Scenarios Evaluated:{RESET} {total_scenarios}")
        print(f"{BOLD}Total Scenarios Passed:{RESET}    {total_passed}")
        overall_badge = GREEN if avg_score >= 85.0 else RED
        print(f"{BOLD}Mean Quality Score:{RESET}        {overall_badge}{avg_score:.1f}%{RESET}")
        print(f"{GREEN}{'=' * 76}{RESET}\n")

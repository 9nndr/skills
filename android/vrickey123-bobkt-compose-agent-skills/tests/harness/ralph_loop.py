#!/usr/bin/env python3
"""
ralph_loop.py - Ralph Iterative Improvement Loop Controller.

Implements the iterative feedback loop:
Generate → Evaluate → Analyze → Re-generate (with feedback)

Stop conditions:
- Quality threshold met (e.g. >= 85)
- Perfect score (100)
- Max iterations reached (default: 5)
- Score stagnation or regression
"""

from typing import Callable, Optional
from tests.harness.evaluator import CodeEvaluator
from tests.harness.feedback_builder import FeedbackBuilder
from tests.harness.models import (
    AcceptanceCriteria,
    RalphIteration,
    RalphLoopResult,
    Scenario,
)


class RalphLoopController:
    """Orchestrates iterative code generation and validation until quality threshold is met."""

    def __init__(
        self,
        max_iterations: int = 5,
        threshold: float = 85.0,
    ):
        self.max_iterations = max_iterations
        self.threshold = threshold

    def run(
        self,
        scenario: Scenario,
        criteria: Optional[AcceptanceCriteria],
        code_generator: Callable[[str], str],
    ) -> RalphLoopResult:
        """
        Executes the Ralph Loop for a scenario.
        code_generator is a callable taking a prompt string and returning generated Kotlin code.
        """
        iterations = []
        current_prompt = scenario.prompt
        previous_score = -1.0
        final_score = 0.0
        converged = False
        reason = ""

        for i in range(1, self.max_iterations + 1):
            # 1. Generate code
            code = code_generator(current_prompt)

            # 2. Evaluate code
            evaluation = CodeEvaluator.evaluate(code, scenario, criteria)
            final_score = evaluation.score

            iterations.append(RalphIteration(
                iteration=i,
                score=evaluation.score,
                passed=evaluation.passed,
                feedback=evaluation.feedback,
                code=code
            ))

            # 3. Check stop conditions
            if evaluation.score >= 100.0:
                converged = True
                reason = f"Achieved perfect score (100.0) on iteration {i}."
                break

            if evaluation.score >= self.threshold and evaluation.passed:
                converged = True
                reason = f"Exceeded quality threshold ({evaluation.score} >= {self.threshold}) on iteration {i}."
                break

            if previous_score >= 0 and evaluation.score < previous_score:
                reason = f"Score regressed from {previous_score} to {evaluation.score} on iteration {i}."
                break

            if i >= self.max_iterations:
                reason = f"Reached maximum iterations ({self.max_iterations}) without reaching threshold {self.threshold}."
                break

            previous_score = evaluation.score

            # 4. Analyze and build refinement prompt for next iteration
            current_prompt = FeedbackBuilder.build_refinement_prompt(
                scenario.prompt, evaluation, iteration=i
            )

        return RalphLoopResult(
            scenario_name=scenario.name,
            final_score=final_score,
            converged=converged,
            iterations=iterations,
            reason=reason,
        )

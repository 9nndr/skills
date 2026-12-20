#!/usr/bin/env python3
"""
models.py - Data structures and models for Skill Evaluation Test Harness.

Mirrors and extends the Microsoft Skills testing workflow specification:
https://github.com/microsoft/skills/blob/main/tests/README.md
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ScenarioConfig:
    """Configuration settings for LLM generation within a scenario file."""
    model: str = "gpt-4"
    max_tokens: int = 2000
    temperature: float = 0.3


@dataclass
class Scenario:
    """Individual test scenario defining prompt, expected rules, and mock output."""
    name: str
    prompt: str
    expected_patterns: List[str] = field(default_factory=list)
    forbidden_patterns: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    mock_response: str = ""


@dataclass
class AcceptanceCriteria:
    """Criteria parsed from tests/scenarios/<skill>/acceptance-criteria.md."""
    skill_name: str
    correct_imports: List[str] = field(default_factory=list)
    forbidden_imports: List[str] = field(default_factory=list)
    correct_patterns: List[str] = field(default_factory=list)
    forbidden_patterns: List[str] = field(default_factory=list)
    raw_markdown: str = ""


@dataclass
class PatternMatchResult:
    """Result of matching a single positive or negative pattern against code."""
    pattern: str
    matched: bool
    is_positive: bool
    line_number: Optional[int] = None
    snippet: str = ""


@dataclass
class ScenarioEvaluation:
    """Outcome of evaluating code for a single scenario."""
    scenario_name: str
    passed: bool
    score: float  # 0.0 to 100.0
    matched_expected: List[str] = field(default_factory=list)
    missing_expected: List[str] = field(default_factory=list)
    matched_forbidden: List[str] = field(default_factory=list)
    feedback: str = ""
    generated_code: str = ""


@dataclass
class RalphIteration:
    """Diagnostic data for a single step in the Ralph iterative improvement loop."""
    iteration: int
    score: float
    passed: bool
    feedback: str
    code: str


@dataclass
class RalphLoopResult:
    """Result of running Ralph Loop on a scenario."""
    scenario_name: str
    final_score: float
    converged: bool
    iterations: List[RalphIteration] = field(default_factory=list)
    reason: str = ""


@dataclass
class SkillEvaluationReport:
    """Aggregated evaluation results across all scenarios for a skill."""
    skill_name: str
    total_scenarios: int
    passed_scenarios: int
    overall_score: float
    scenario_results: List[ScenarioEvaluation] = field(default_factory=list)
    ralph_results: Optional[List[RalphLoopResult]] = None

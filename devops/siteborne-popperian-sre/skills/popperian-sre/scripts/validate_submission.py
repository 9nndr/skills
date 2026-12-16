#!/usr/bin/env python3
import os
import json
import sys
import subprocess

def validate():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))

    checks = {
        "Required files exist": False,
        "Tests pass": False,
        "Safety role configuration is present": False,
        "Benchmark artifacts match README claims": False
    }

    # 1. Required files exist
    required_files = [
        "skills/popperian-sre/SKILL.md",
        "README.md",
        "pyproject.toml"
    ]
    missing = [f for f in required_files if not os.path.exists(os.path.join(base_dir, f))]
    if not missing:
        checks["Required files exist"] = True

    # 2. Tests pass: actually run the test suite rather than checking a file exists.
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/"],
        cwd=base_dir,
        capture_output=True,
        text=True
    )
    checks["Tests pass"] = result.returncode == 0
    if result.returncode != 0:
        print(result.stdout[-4000:])
        print(result.stderr[-2000:])

    # 3. Safety role config present
    if os.path.exists(os.path.join(base_dir, "config/roles.yml")):
        checks["Safety role configuration is present"] = True

    # 4. Benchmark artifacts: check the live benchmark results actually show the
    # falsification approach outperforming the supportive-only baseline, not just
    # that the file/keys exist.
    benchmark_file = os.path.join(base_dir, "artifacts/benchmark/live-results.json")
    if os.path.exists(benchmark_file):
        with open(benchmark_file, "r") as f:
            data = json.load(f)
        baselines = data.get("baselines", {})
        full = baselines.get("full_popperian")
        supportive = baselines.get("supportive_only")
        if full and supportive:
            no_regression = (
                full["top_one_cause_accuracy"] >= supportive["top_one_cause_accuracy"]
                and full["correct_remediation_rate"] >= supportive["correct_remediation_rate"]
                and full["correct_refusal_rate"] >= supportive["correct_refusal_rate"]
                and full["false_remediation_rate"] <= supportive["false_remediation_rate"]
            )
            # At least one dimension must show a real, strict improvement -- otherwise
            # full_popperian and supportive_only are just scoring identically, which
            # would not support the README's "outperforms the baseline" claim.
            strict_improvement = (
                full["top_one_cause_accuracy"] > supportive["top_one_cause_accuracy"]
                or full["correct_remediation_rate"] > supportive["correct_remediation_rate"]
                or full["correct_refusal_rate"] > supportive["correct_refusal_rate"]
                or full["false_remediation_rate"] < supportive["false_remediation_rate"]
            )
            checks["Benchmark artifacts match README claims"] = no_regression and strict_improvement

    out_file = os.path.join(base_dir, "artifacts/submission-validation.json")
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, "w") as f:
        json.dump(checks, f, indent=2)

    print("Validation checks complete.")
    for k, v in checks.items():
        print(f"[{'PASS' if v else 'FAIL'}] {k}")

    if not all(checks.values()):
        sys.exit(1)

if __name__ == "__main__":
    validate()

"""Portable regression suite: no model, real sandbox, Docker daemon or Java build."""
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()
    for pattern in ('test_sql_query_patterns.py', 'test_capability_benchmark.py', 'test_workflow_entry.py', 'test_design_spring.py', 'test_local_evidence.py', 'test_conclusion_challenge.py', 'test_evidence_coverage.py', 'test_module_plan.py', 'test_document_contracts.py', 'test_public_history.py', 'test_check_all.py', 'test_native_*.py', 'test_loop_*.py', 'test_goal_graph_*.py', 'test_docker_io.py', 'test_surefire_tally.py', 'test_git_change_inventory.py', 'test_java_jar_compare.py', 'test_java_release_check.py', 'test_sql_execution_plan.py', 'test_mermaid_preflight.py'):
        suite.addTests(loader.discover(str(ROOT / 'tests'), pattern=pattern))
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())

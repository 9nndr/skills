#!/usr/bin/env python3
"""
test_harness.py - Unit tests for Skill Evaluation Test Harness.

Verifies:
- AcceptanceCriteriaLoader parsing logic
- CodeEvaluator pattern matching and scoring rules
- FeedbackBuilder critique generation
- RalphLoopController iteration and stopping conditions
- MarkdownReporter artifact generation
"""

import sys
import unittest
from pathlib import Path

# Ensure repo root in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.harness.criteria_loader import AcceptanceCriteriaLoader
from tests.harness.evaluator import CodeEvaluator
from tests.harness.feedback_builder import FeedbackBuilder
from tests.harness.models import AcceptanceCriteria, Scenario
from tests.harness.ralph_loop import RalphLoopController
from tests.harness.reporters.markdown import MarkdownReporter
from tests.harness.runner import evaluate_skill, find_scenarios_root


class TestCriteriaLoader(unittest.TestCase):
    def test_load_arch_testing_strategies(self):
        criteria_file = find_scenarios_root() / "arch-testing-strategies" / "acceptance-criteria.md"
        self.assertTrue(criteria_file.exists())

        criteria = AcceptanceCriteriaLoader.load_from_file(criteria_file)
        self.assertEqual(criteria.skill_name, "arch-testing-strategies")
        self.assertTrue(any("createAndroidComposeRule" in imp for imp in criteria.correct_imports))
        self.assertTrue(any("Thread" in imp or "InstantTaskExecutorRule" in imp for imp in criteria.forbidden_imports))


class TestCodeEvaluator(unittest.TestCase):
    def setUp(self):
        self.scenario = Scenario(
            name="test_sample",
            prompt="Write a test",
            expected_patterns=["@Test", "assertEquals"],
            forbidden_patterns=["Thread\\.sleep"],
        )

    def test_evaluator_perfect_score(self):
        code = """
        @Test
        fun testFoo() {
            assertEquals(1, 1)
        }
        """
        eval_res = CodeEvaluator.evaluate(code, self.scenario)
        self.assertTrue(eval_res.passed)
        self.assertEqual(eval_res.score, 100.0)
        self.assertEqual(len(eval_res.missing_expected), 0)
        self.assertEqual(len(eval_res.matched_forbidden), 0)

    def test_evaluator_missing_pattern(self):
        code = """
        @Test
        fun testFoo() {
            val result = 1 + 1
        }
        """
        eval_res = CodeEvaluator.evaluate(code, self.scenario)
        self.assertFalse(eval_res.passed)
        self.assertEqual(eval_res.score, 50.0)
        self.assertIn("assertEquals", eval_res.missing_expected)

    def test_evaluator_forbidden_pattern_penalty(self):
        code = """
        @Test
        fun testFoo() {
            Thread.sleep(100)
            assertEquals(1, 1)
        }
        """
        eval_res = CodeEvaluator.evaluate(code, self.scenario)
        self.assertFalse(eval_res.passed)
        self.assertLess(eval_res.score, 100.0)
        self.assertIn("Thread\\.sleep", eval_res.matched_forbidden)


class TestFeedbackBuilder(unittest.TestCase):
    def test_feedback_prompt_construction(self):
        scenario = Scenario(
            name="test_sample",
            prompt="Implement ViewModel",
            expected_patterns=["WhileSubscribed"],
            forbidden_patterns=["GlobalScope"],
        )
        code = "class BadViewModel : ViewModel() { val scope = GlobalScope }"
        eval_res = CodeEvaluator.evaluate(code, scenario)

        feedback = FeedbackBuilder.build_refinement_prompt(
            scenario.prompt, eval_res, iteration=1
        )
        self.assertIn("WhileSubscribed", feedback)
        self.assertIn("GlobalScope", feedback)
        self.assertIn("Iteration 1", feedback)


class TestRalphLoop(unittest.TestCase):
    def test_ralph_loop_immediate_convergence(self):
        scenario = Scenario(
            name="immediate_pass",
            prompt="Return clean code",
            expected_patterns=["val clean = true"],
            mock_response="val clean = true",
        )
        controller = RalphLoopController(max_iterations=3, threshold=85.0)

        result = controller.run(scenario, None, lambda p: "val clean = true")
        self.assertTrue(result.converged)
        self.assertEqual(result.final_score, 100.0)
        self.assertEqual(len(result.iterations), 1)

    def test_ralph_loop_iterative_improvement(self):
        scenario = Scenario(
            name="iterative_pass",
            prompt="Return clean code",
            expected_patterns=["step1", "step2"],
            mock_response="step1\nstep2",
        )
        controller = RalphLoopController(max_iterations=3, threshold=85.0)

        step_counter = 0

        def improving_generator(prompt: str) -> str:
            nonlocal step_counter
            step_counter += 1
            if step_counter == 1:
                return "step1"  # 50%
            return "step1\nstep2"  # 100%

        result = controller.run(scenario, None, improving_generator)
        self.assertTrue(result.converged)
        self.assertEqual(result.final_score, 100.0)
        self.assertEqual(len(result.iterations), 2)


class TestMarkdownReporter(unittest.TestCase):
    def test_generate_markdown_report(self):
        scenarios_root = find_scenarios_root()
        report = evaluate_skill(
            skill_name="arch-testing-strategies",
            scenarios_root=scenarios_root,
            use_mock=True,
        )
        md = MarkdownReporter.generate_report([report])
        self.assertIn("# Skill Evaluation Test Harness Report", md)
        self.assertIn("arch-testing-strategies", md)
        self.assertIn("100.0%", md)


class TestReadmeTemplateVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        script_path = REPO_ROOT / "arch-testing-strategies" / "scripts" / "verify_skills.py"
        spec = importlib.util.spec_from_file_location("verify_skills", script_path)
        cls.verify_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.verify_module)

    def test_readme_templates_all_listed_and_valid(self):
        result = self.verify_module.VerificationResult()
        self.verify_module.verify_readme_templates(REPO_ROOT, result, verbose=False)
        self.assertEqual(result.failed, 0, f"Failures: {result.errors}")
        self.assertGreater(result.passed, 150)

    def test_readme_section_must_exist(self):
        result = self.verify_module.VerificationResult()
        # Non-existent directory should report failure
        fake_path = REPO_ROOT / "non_existent_dir_123"
        self.verify_module.verify_readme_templates(fake_path, result, verbose=False)
        self.assertEqual(result.failed, 1)

class TestPromptScaffoldingVerification(unittest.TestCase):
    """Verifies that Pattern 1: List Prompt, Pattern 1: Detail Prompt, and Pattern 2: Detail Prompt generate expected results."""

    @classmethod
    def setUpClass(cls):
        cls.scenarios_root = find_scenarios_root()
        cls.skill_name = "arch-template-driven-agent-framework"
        cls.report = evaluate_skill(
            skill_name=cls.skill_name,
            scenarios_root=cls.scenarios_root,
            use_mock=True,
        )

    def test_all_scenarios_pass_in_skill_report(self):
        self.assertGreaterEqual(self.report.total_scenarios, 4)
        self.assertEqual(self.report.passed_scenarios, self.report.total_scenarios)
        self.assertEqual(self.report.overall_score, 100.0)

    def test_pattern1_list_prompt_evaluates_expected_results(self):
        evals = {e.scenario_name: e for e in self.report.scenario_results}
        self.assertIn("pattern1_list_prompt_scaffolding", evals)
        res = evals["pattern1_list_prompt_scaffolding"]
        self.assertTrue(res.passed)
        self.assertEqual(res.score, 100.0)
        self.assertIn(":feature:article-list", res.matched_expected)
        self.assertIn("ArticleListViewModel", res.matched_expected)
        self.assertIn("ArticleListUiState", res.matched_expected)
        self.assertIn("ArticleListScreen", res.matched_expected)
        self.assertEqual(len(res.matched_forbidden), 0)

    def test_pattern1_detail_prompt_evaluates_expected_results(self):
        evals = {e.scenario_name: e for e in self.report.scenario_results}
        self.assertIn("pattern1_detail_prompt_scaffolding", evals)
        res = evals["pattern1_detail_prompt_scaffolding"]
        self.assertTrue(res.passed)
        self.assertEqual(res.score, 100.0)
        self.assertIn(":feature:article-detail", res.matched_expected)
        self.assertIn("ArticleDetailViewModel", res.matched_expected)
        self.assertIn("ArticleDetailUiState", res.matched_expected)
        self.assertIn("ArticleDetailScreen", res.matched_expected)
        self.assertIn("ArticlesRepository", res.matched_expected)
        self.assertEqual(len(res.matched_forbidden), 0)

    def test_pattern2_detail_prompt_evaluates_expected_results(self):
        evals = {e.scenario_name: e for e in self.report.scenario_results}
        self.assertIn("pattern2_detail_prompt_scaffolding", evals)
        res = evals["pattern2_detail_prompt_scaffolding"]
        self.assertTrue(res.passed)
        self.assertEqual(res.score, 100.0)
        self.assertIn(":feature:article-detail", res.matched_expected)
        self.assertIn("ArticleDetail", res.matched_expected)
        self.assertIn("DetailInsetItem", res.matched_expected)
        self.assertIn("ArticleDetailRepository", res.matched_expected)
        self.assertIn("ArticleDetailEntityDao", res.matched_expected)
        self.assertEqual(len(res.matched_forbidden), 0)

    def test_scaffolder_cli_generates_isolated_list_and_detail_modules(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = REPO_ROOT / "arch-template-driven-agent-framework" / "scripts" / "scaffold_feature.py"
            cmd = [
                sys.executable,
                str(script_path),
                "--name", "Article",
                "--package", "com.example.fooapp.feature.article",
                "--output", tmpdir,
                "--skip-core",
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"scaffold_feature.py failed: {res.stderr}")

            out_path = Path(tmpdir)
            list_ui = out_path / "feature" / "article-list" / "src" / "main" / "kotlin" / "com" / "example" / "fooapp" / "feature" / "article" / "ui"
            detail_ui = out_path / "feature" / "article-detail" / "src" / "main" / "kotlin" / "com" / "example" / "fooapp" / "feature" / "article" / "ui"

            # List feature checks: List files present, detail files ABSENT
            self.assertTrue((list_ui / "ArticleListUiState.kt").exists())
            self.assertTrue((list_ui / "ArticleListViewModel.kt").exists())
            self.assertTrue((list_ui / "ArticleListScreen.kt").exists())
            self.assertFalse((list_ui / "ArticleDetailViewModel.kt").exists())
            self.assertFalse((list_ui / "ArticleDetailScreen.kt").exists())

            # Detail feature checks: Detail files present, list files ABSENT
            self.assertTrue((detail_ui / "ArticleDetailViewModel.kt").exists())
            self.assertTrue((detail_ui / "ArticleDetailScreen.kt").exists())
            self.assertFalse((detail_ui / "ArticleListViewModel.kt").exists())
            self.assertFalse((detail_ui / "ArticleListScreen.kt").exists())

            # Data repository check: OfflineFirst repository generated
            data_repo = out_path / "feature" / "article-data" / "src" / "main" / "kotlin" / "com" / "example" / "fooapp" / "feature" / "article" / "data" / "repository" / "OfflineFirstArticlesRepository.kt"
            self.assertTrue(data_repo.exists())

            # Module registration check: individual modules included, no monolithic module
            settings_snippet = (out_path / "gradle-sync" / "settings_gradle_snippet.txt").read_text(encoding="utf-8")
            self.assertIn('include(":feature:article-list")', settings_snippet)
            self.assertIn('include(":feature:article-detail")', settings_snippet)


class TestAppDatabaseVerification(unittest.TestCase):
    """Verifies that the AppDatabase file name is not equal to 'fooApp-appdatabase.db' and 'fooApp' was replaced with consuming app name."""

    def test_architecture_verification_prompt_includes_rule_9(self):
        prompt_file = REPO_ROOT / "arch-template-driven-agent-framework" / "assets" / "ArchitectureVerificationPromptTemplate.md"
        content = prompt_file.read_text(encoding="utf-8")
        self.assertIn("Rule 9", content)
        self.assertIn("fooApp-appdatabase.db", content)
        self.assertIn("replaced with consuming project's app name", content)

    def test_database_name_scenario_evaluates_and_forbids_placeholder(self):
        scenarios_root = find_scenarios_root()
        report = evaluate_skill(
            skill_name="core-database-item-dao",
            scenarios_root=scenarios_root,
            use_mock=True,
        )
        self.assertEqual(report.passed_scenarios, report.total_scenarios)
        evals = {e.scenario_name: e for e in report.scenario_results}
        self.assertIn("app_database_hilt_module_database_name", evals)
        res = evals["app_database_hilt_module_database_name"]
        self.assertTrue(res.passed)
        self.assertEqual(res.score, 100.0)
        self.assertIn('"articleApp-appdatabase\\.db"', res.matched_expected)
        self.assertEqual(len(res.matched_forbidden), 0)

    def test_database_name_validation_fails_on_unreplaced_placeholder(self):
        evaluator = CodeEvaluator()
        scenario = Scenario(
            name="test_db_name",
            prompt="Create AppDatabaseHiltModule",
            expected_patterns=['"articleApp-appdatabase\\.db"'],
            forbidden_patterns=['"fooApp-appdatabase\\.db"'],
        )
        bad_code = 'Room.databaseBuilder(context, AppDatabase::class.java, "fooApp-appdatabase.db")'
        eval_result = evaluator.evaluate(bad_code, scenario)
        self.assertFalse(eval_result.passed)
        self.assertIn('"fooApp-appdatabase\\.db"', eval_result.matched_forbidden)

        good_code = 'Room.databaseBuilder(context, AppDatabase::class.java, "articleApp-appdatabase.db")'
        eval_result_good = evaluator.evaluate(good_code, scenario)
        self.assertTrue(eval_result_good.passed)

    def test_scaffolder_generates_parameterized_database_name(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = REPO_ROOT / "arch-template-driven-agent-framework" / "scripts" / "scaffold_feature.py"
            cmd = [
                sys.executable,
                str(script_path),
                "--name", "Article",
                "--package", "com.example.fooapp.feature.article",
                "--output", tmpdir,
                "--core-only",
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"scaffold_feature.py failed: {res.stderr}")

            out_path = Path(tmpdir)
            db_module = out_path / "core" / "database" / "src" / "main" / "kotlin" / "com" / "example" / "fooapp" / "core" / "database" / "di" / "DatabaseHiltModule.kt"
            self.assertTrue(db_module.exists())
            db_code = db_module.read_text(encoding="utf-8")
            self.assertNotIn('"fooApp-appdatabase.db"', db_code)
            self.assertIn('"articleApp-appdatabase.db"', db_code)


class TestRetrofit3MigrationVerification(unittest.TestCase):
    """Verifies Retrofit 3.0.0 and Square's converter-kotlinx-serialization across scaffolding and docs."""

    def test_scaffolder_generates_retrofit_3_with_squareup_converter(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = REPO_ROOT / "arch-template-driven-agent-framework" / "scripts" / "scaffold_feature.py"
            cmd = [
                sys.executable,
                str(script_path),
                "--name", "Article",
                "--package", "com.example.fooapp.feature.article",
                "--output", tmpdir,
                "--core-only",
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"scaffold_feature.py failed: {res.stderr}")

            out_path = Path(tmpdir)
            toml = (out_path / "gradle" / "libs.versions.toml").read_text(encoding="utf-8")
            net_gradle = (out_path / "core" / "network" / "build.gradle.kts").read_text(encoding="utf-8")
            net_hilt = (
                out_path / "core" / "network" / "src" / "main" / "kotlin"
                / "com" / "example" / "fooapp" / "core" / "network" / "di" / "NetworkHiltModule.kt"
            ).read_text(encoding="utf-8")

            self.assertIn('retrofit = "3.0.0"', toml)
            self.assertNotIn('retrofit = "2.11.0"', toml)
            self.assertIn('name = "converter-kotlinx-serialization"', toml)
            self.assertIn('name = "mockwebserver"', toml)
            self.assertIn('name = "kotlinx-coroutines-test"', toml)
            self.assertNotIn("jakewharton", toml.lower())

            self.assertIn("api(libs.okhttp)", net_gradle)
            self.assertIn("implementation(libs.retrofit)", net_gradle)
            self.assertIn("implementation(libs.retrofit.converter.kotlinx.serialization)", net_gradle)
            self.assertIn("testImplementation(libs.junit)", net_gradle)
            self.assertIn("testImplementation(libs.mockwebserver)", net_gradle)
            self.assertIn("testImplementation(libs.kotlinx.coroutines.test)", net_gradle)

            self.assertIn("import retrofit2.converter.kotlinx.serialization.asConverterFactory", net_hilt)
            self.assertNotIn("jakewharton", net_hilt.lower())

            safe_net = (
                out_path / "core" / "network" / "src" / "main" / "kotlin"
                / "com" / "example" / "fooapp" / "core" / "network" / "util" / "SafeNetworkCall.kt"
            ).read_text(encoding="utf-8")
            self.assertIn("suspend fun <T> safeRemoteCall(", safe_net)
            self.assertNotIn("suspend inline fun <T> safeRemoteCall(", safe_net)

            # Ephemeral gradle-sync lifecycle: no duplicate catalog files and auto-ignored via .gitignore
            self.assertFalse((out_path / "gradle-sync" / "libs.versions.toml").exists())
            self.assertFalse((out_path / "gradle-sync" / "libs_versions_toml_snippet.txt").exists())
            self.assertTrue((out_path / "gradle-sync" / ".gitignore").exists())

    def test_gradle_sync_is_excluded_from_git_staging(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            subprocess.run(["git", "init"], cwd=tmpdir, capture_output=True, check=True)
            script_path = REPO_ROOT / "arch-template-driven-agent-framework" / "scripts" / "scaffold_feature.py"
            res = subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    "--name", "Article",
                    "--package", "com.example.fooapp.feature.article",
                    "--output", tmpdir,
                    "--core-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"scaffold_feature.py failed: {res.stderr}")

            staged = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.splitlines()
            self.assertIn("gradle/libs.versions.toml", staged)
            self.assertFalse(any(p.startswith("gradle-sync/") for p in staged), f"gradle-sync was staged: {staged}")

    def test_docs_use_retrofit_3_and_squareup_converter(self):
        core_net_doc = (REPO_ROOT / "core-network" / "references" / "documentation.md").read_text(encoding="utf-8")
        self.assertIn("com.squareup.retrofit2:converter-kotlinx-serialization", core_net_doc)
        self.assertNotIn("jakewharton", core_net_doc.lower())

        for rel_path in (
            "arch-template-driven-agent-framework/assets/FeatureScaffoldingPromptTemplate.md",
            "arch-multi-module-project-structure/references/documentation.md",
        ):
            content = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            self.assertIn('retrofit = "3.0.0"', content, f"Expected Retrofit 3.0.0 in {rel_path}")
            self.assertNotIn('retrofit = "2.11.0"', content, f"Legacy Retrofit 2.11.0 found in {rel_path}")
            self.assertIn('name = "converter-kotlinx-serialization"', content, f"Missing converter in {rel_path}")
            self.assertIn('name = "mockwebserver"', content, f"Missing mockwebserver in {rel_path}")
            self.assertIn('name = "kotlinx-coroutines-test"', content, f"Missing kotlinx-coroutines-test in {rel_path}")

        sys_design_doc = (REPO_ROOT / "arch-mobile-system-design" / "references/documentation.md").read_text(encoding="utf-8")
        self.assertIn('name = "converter-kotlinx-serialization"', sys_design_doc)

        mock_test_tmpl = (
            REPO_ROOT / "arch-testing-strategies" / "assets" / "RetrofitRemoteDataSourceMockWebServerTestTemplate.md"
        ).read_text(encoding="utf-8")
        self.assertIn("DataError.Network.NOT_FOUND", mock_test_tmpl)
        self.assertIn("DataError.Network.SERVER_ERROR", mock_test_tmpl)
        self.assertIn("DataError.Network.SERIALIZATION", mock_test_tmpl)


if __name__ == "__main__":
    unittest.main()


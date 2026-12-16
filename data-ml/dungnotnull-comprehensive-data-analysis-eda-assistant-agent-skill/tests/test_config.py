"""Tests for config.settings and config.skill_registry."""

from __future__ import annotations

import pytest

from config import (
    FeatureFlags,
    LLMSettings,
    LogLevel,
    OutputFormat,
    Settings,
    SkillRegistry,
    SkillRegistryError,
    StatisticalThresholds,
    get_settings,
)


class TestSettings:
    def test_defaults(self):
        s = Settings()
        assert s.skill_slug == "comprehensive-data-analysis"
        assert s.skill_id == 47
        assert s.log_level == LogLevel.INFO
        assert s.output_format == OutputFormat.markdown
        assert isinstance(s.thresholds, StatisticalThresholds)
        assert isinstance(s.flags, FeatureFlags)
        assert isinstance(s.llm, LLMSettings)

    def test_from_env_overrides(self, monkeypatch):
        monkeypatch.setenv("EDA_LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("EDA_OUTPUT_FORMAT", "json")
        monkeypatch.setenv("EDA_SKILL_ID", "99")
        monkeypatch.setenv("EDA_LLM_MODEL", "custom-model")
        monkeypatch.setenv("EDA_IQR_MULTIPLIER", "3.0")
        monkeypatch.setenv("EDA_ENABLE_ISOLATION_FOREST", "false")
        s = Settings.from_env()
        assert s.log_level == LogLevel.DEBUG
        assert s.output_format == OutputFormat.json
        assert s.skill_id == 99
        assert s.llm.model == "custom-model"
        assert s.thresholds.iqr_multiplier == 3.0
        assert s.flags.enable_isolation_forest is False

    def test_from_env_invalid_log_level_falls_back(self, monkeypatch):
        monkeypatch.setenv("EDA_LOG_LEVEL", "NOPE")
        s = Settings.from_env()
        assert s.log_level == LogLevel.INFO

    def test_from_env_arxiv_cats(self, monkeypatch):
        monkeypatch.setenv("EDA_ARXIV_CATS", "stat.ML, cs.LG , stat.CO")
        s = Settings.from_env()
        assert s.arxiv_categories == ("stat.ML", "cs.LG", "stat.CO")

    def test_with_overrides_returns_new_instance(self, settings):
        new = settings.with_overrides(skill_version="2.0.0")
        assert new.skill_version == "2.0.0"
        assert settings.skill_version == "1.0.0"
        assert new is not settings

    def test_get_settings_cached(self):
        a = get_settings()
        b = get_settings()
        assert a is b

    def test_frozen(self):
        with pytest.raises(AttributeError):
            Settings().skill_slug = "x"  # type: ignore[misc]


class TestSkillRegistry:
    def test_load_manifest(self, registry):
        assert len(registry) == 9
        assert "comprehensive-data-analysis" in registry

    def test_resolve_unknown(self, registry):
        with pytest.raises(SkillRegistryError):
            registry.resolve("nope")

    def test_list_skills_by_kind(self, registry):
        subs = registry.list_skills(kind="sub-agent")
        assert len(subs) == 7
        routers = registry.list_skills(kind="router")
        assert [r.name for r in routers] == ["eda-router"]

    def test_execution_order_respects_deps(self, registry):
        order = registry.execution_order("comprehensive-data-analysis")
        assert order[-1] == "comprehensive-data-analysis"
        assert order[0] == "sub-descriptive-statistics"
        # report-synthesis runs after every sub-agent it depends on
        rs_index = order.index("sub-report-synthesis")
        for dep in (
            "sub-descriptive-statistics",
            "sub-missing-data-diagnostics",
            "sub-outlier-detection",
            "sub-relationship-discovery",
            "sub-visualization-selector",
            "sub-data-quality-flagging",
        ):
            assert order.index(dep) < rs_index

    def test_all_quality_gates(self, registry):
        gates = registry.all_quality_gates()
        assert len(gates) >= 16

    def test_invalid_manifest_rejected(self, tmp_path):
        import json

        bad = {"schema_version": "eda-skill-registry/v1", "skills": [{"name": "x"}]}
        p = tmp_path / "m.json"
        p.write_text(json.dumps(bad), encoding="utf-8")
        with pytest.raises(SkillRegistryError):
            SkillRegistry.load_manifest(p)

    def test_cyclic_dependency_detected(self, registry):
        from config import SkillRecord

        reg = SkillRegistry()
        reg.register(
            SkillRecord(
                name="a",
                description="desc a",
                kind="sub-agent",
                path="a.md",
                role="r",
                depends_on=("b",),
            )
        )
        reg.register(
            SkillRecord(
                name="b",
                description="desc b",
                kind="sub-agent",
                path="b.md",
                role="r",
                depends_on=("a",),
            )
        )
        with pytest.raises(SkillRegistryError):
            reg.execution_order("a")

"""Type-safe runtime configuration for the Comprehensive Data Analysis & EDA skill.

All tunable parameters (paths, LLM parameters, statistical thresholds, feature
flags) live here so callers can override behavior through environment variables
without editing library code. ``Settings`` is a frozen dataclass; build it with
``Settings.from_env()`` (cached via :func:`get_settings`).
"""

from __future__ import annotations

import logging
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Any


class LogLevel(str, Enum):
    """Structured logging level enum."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class OutputFormat(str, Enum):
    """Supported EDA report output formats."""

    markdown = "markdown"
    json = "json"
    html = "html"


def _coerce_bool(value: str | bool | None, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return value.strip().lower() in {"1", "true", "yes", "on", "y"}


def _coerce_int(value: str | int | None, default: int) -> int:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _coerce_float(value: str | float | None, default: float) -> float:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _split_env(name: str) -> tuple[str, ...] | None:
    raw = os.getenv(name, "").strip()
    if not raw:
        return None
    return tuple(part.strip() for part in raw.split(",") if part.strip())


def _split_env_from(env: Mapping[str, str], name: str) -> tuple[str, ...] | None:
    raw = env.get(name, "").strip()
    if not raw:
        return None
    return tuple(part.strip() for part in raw.split(",") if part.strip())


@dataclass(frozen=True)
class LLMSettings:
    """LLM provider parameters used by the harness for synthesis steps.

    The EDA skill performs all numeric/statistical work deterministically in
    Python. The LLM is only used for narrative synthesis, chart-text
    generation, and routing decisions, so these settings are deliberately
    conservative on token usage.
    """

    model: str = "gpt-4o-mini"
    temperature: float = 0.2
    max_response_tokens: int = 2048
    max_context_tokens: int = 31_000
    request_timeout_seconds: int = 60
    max_retries: int = 3
    fallback_model: str = "gpt-4o-mini"
    enable_streaming: bool = False

    @classmethod
    def from_env(cls) -> LLMSettings:
        return cls(
            model=os.getenv("EDA_LLM_MODEL", cls.model),
            temperature=_coerce_float(os.getenv("EDA_LLM_TEMPERATURE"), cls.temperature),
            max_response_tokens=_coerce_int(
                os.getenv("EDA_LLM_MAX_RESPONSE_TOKENS"), cls.max_response_tokens
            ),
            max_context_tokens=_coerce_int(
                os.getenv("EDA_LLM_MAX_CONTEXT_TOKENS"), cls.max_context_tokens
            ),
            request_timeout_seconds=_coerce_int(
                os.getenv("EDA_LLM_TIMEOUT"), cls.request_timeout_seconds
            ),
            max_retries=_coerce_int(os.getenv("EDA_LLM_MAX_RETRIES"), cls.max_retries),
            fallback_model=os.getenv("EDA_LLM_FALLBACK_MODEL", cls.fallback_model),
            enable_streaming=_coerce_bool(os.getenv("EDA_LLM_STREAMING")),
        )


@dataclass(frozen=True)
class StatisticalThresholds:
    """Statistical decision thresholds shared across the engine tools.

    Centralizing thresholds keeps the sub-skills and the Python tools in
    agreement and makes tuning a one-line change.
    """

    iqr_multiplier: float = 1.5
    zscore_threshold: float = 3.0
    isolation_forest_contamination: float = 0.05
    isolation_forest_random_state: int = 42
    missing_mcar_threshold: float = 0.05
    missing_high_rate_threshold: float = 0.4
    duplicate_flag_threshold: float = 0.05
    imbalance_severe_ratio: float = 0.1
    imbalance_moderate_ratio: float = 0.2
    correlation_strong: float = 0.7
    correlation_moderate: float = 0.4
    significance_alpha: float = 0.05
    cardinality_high_threshold: int = 50
    cardinality_low_threshold: int = 5
    min_samples_for_test: int = 30

    @classmethod
    def from_env(cls) -> StatisticalThresholds:
        return cls(
            iqr_multiplier=_coerce_float(os.getenv("EDA_IQR_MULTIPLIER"), cls.iqr_multiplier),
            zscore_threshold=_coerce_float(os.getenv("EDA_ZSCORE_THRESHOLD"), cls.zscore_threshold),
            isolation_forest_contamination=_coerce_float(
                os.getenv("EDA_IF_CONTAMINATION"), cls.isolation_forest_contamination
            ),
            isolation_forest_random_state=_coerce_int(
                os.getenv("EDA_IF_RANDOM_STATE"), cls.isolation_forest_random_state
            ),
            missing_mcar_threshold=_coerce_float(
                os.getenv("EDA_MISSING_MCAR_THRESHOLD"), cls.missing_mcar_threshold
            ),
            missing_high_rate_threshold=_coerce_float(
                os.getenv("EDA_MISSING_HIGH_RATE"), cls.missing_high_rate_threshold
            ),
            duplicate_flag_threshold=_coerce_float(
                os.getenv("EDA_DUPLICATE_THRESHOLD"), cls.duplicate_flag_threshold
            ),
            correlation_strong=_coerce_float(os.getenv("EDA_CORR_STRONG"), cls.correlation_strong),
            correlation_moderate=_coerce_float(
                os.getenv("EDA_CORR_MODERATE"), cls.correlation_moderate
            ),
            significance_alpha=_coerce_float(os.getenv("EDA_ALPHA"), cls.significance_alpha),
            cardinality_high_threshold=_coerce_int(
                os.getenv("EDA_CARDINALITY_HIGH"), cls.cardinality_high_threshold
            ),
            min_samples_for_test=_coerce_int(
                os.getenv("EDA_MIN_SAMPLES_TEST"), cls.min_samples_for_test
            ),
        )


@dataclass(frozen=True)
class FeatureFlags:
    """System-wide feature flags for graceful degradation and toggling phases."""

    enable_isolation_forest: bool = True
    enable_web_search: bool = True
    enable_visualization_render: bool = True
    enable_knowledge_updater: bool = True
    enable_chain_of_thought_router: bool = True
    strict_quality_gates: bool = True
    emit_events: bool = True
    graceful_llm_fallback: bool = True

    @classmethod
    def from_env(cls) -> FeatureFlags:
        return cls(
            enable_isolation_forest=_coerce_bool(os.getenv("EDA_ENABLE_ISOLATION_FOREST"), True),
            enable_web_search=_coerce_bool(os.getenv("EDA_ENABLE_WEB_SEARCH"), True),
            enable_visualization_render=_coerce_bool(os.getenv("EDA_ENABLE_VIZ_RENDER"), True),
            enable_knowledge_updater=_coerce_bool(os.getenv("EDA_ENABLE_KNOWLEDGE_UPDATER"), True),
            enable_chain_of_thought_router=_coerce_bool(os.getenv("EDA_ENABLE_COT_ROUTER"), True),
            strict_quality_gates=_coerce_bool(os.getenv("EDA_STRICT_QUALITY_GATES"), True),
            emit_events=_coerce_bool(os.getenv("EDA_EMIT_EVENTS"), True),
            graceful_llm_fallback=_coerce_bool(os.getenv("EDA_GRACEFUL_LLM_FALLBACK"), True),
        )


def _default_root() -> Path:
    return Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    """Immutable runtime configuration aggregating all sub-configs."""

    skill_slug: str = "comprehensive-data-analysis"
    skill_version: str = "1.0.0"
    skill_id: int = 47
    cluster: str = "data-science"
    root_dir: Path = field(default_factory=_default_root)
    knowledge_path: Path = field(
        default_factory=lambda: _default_root() / "SECOND-BRAIN-KNOWLEDGE-PAPER.md"
    )
    report_schema_path: Path = field(
        default_factory=lambda: _default_root() / "assets" / "eda-report-schema.json"
    )
    registry_schema_path: Path = field(
        default_factory=lambda: _default_root() / "assets" / "skill-registry-schema.json"
    )
    sample_data_dir: Path = field(
        default_factory=lambda: _default_root() / "assets" / "sample-datasets"
    )
    log_level: LogLevel = LogLevel.INFO
    log_format: str = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    output_format: OutputFormat = OutputFormat.markdown
    arxiv_categories: Sequence[str] = field(
        default_factory=lambda: ("stat.ML", "cs.LG", "stat.ME", "stat.AP")
    )
    source_urls: Sequence[str] = field(
        default_factory=lambda: (
            "https://arxiv.org/abs/1977.1",
            "https://doi.org/10.1007/0-387-28695-0",
            "https://www.jstor.org/stable/2347105",
        )
    )
    domain_keywords: Sequence[str] = field(
        default_factory=lambda: (
            "exploratory data analysis",
            "descriptive statistics",
            "missing data",
            "outlier detection",
            "correlation",
            "skewness",
            "kurtosis",
            "data visualization",
            "tukey",
            "crisp-dm",
            "isolation forest",
            "cramer's v",
            "spearman",
            "pearson",
            "effect size",
            "anova",
            "grammar of graphics",
            "normality",
            "chart",
            "imputation",
        )
    )
    recency_horizon_years: int = 10
    min_relevance_score: float = 0.15
    max_abstract_length: int = 400
    llm: LLMSettings = field(default_factory=LLMSettings)
    thresholds: StatisticalThresholds = field(default_factory=StatisticalThresholds)
    flags: FeatureFlags = field(default_factory=FeatureFlags)

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Build :class:`Settings` from environment overrides.

        Recognized environment variables (prefix ``EDA_``):
            EDA_SKILL_SLUG, EDA_SKILL_VERSION, EDA_SKILL_ID, EDA_CLUSTER,
            EDA_ROOT_DIR, EDA_KNOWLEDGE_PATH, EDA_REPORT_SCHEMA_PATH,
            EDA_LOG_LEVEL, EDA_OUTPUT_FORMAT,
            EDA_ARXIV_CATS, EDA_SOURCE_URLS, EDA_DOMAIN_KEYWORDS,
            EDA_RECENCY_HORIZON, EDA_MIN_RELEVANCE.
        """
        env = env if env is not None else os.environ
        defaults = cls()

        def get(name: str) -> str | None:
            value = env.get(name)
            return value if value and value.strip() else None

        log_level = (get("EDA_LOG_LEVEL") or defaults.log_level.value).upper()
        try:
            log_level_enum = LogLevel(log_level)
        except ValueError:
            log_level_enum = defaults.log_level

        out_fmt = (get("EDA_OUTPUT_FORMAT") or defaults.output_format.value).lower()
        try:
            output_format = OutputFormat(out_fmt)
        except ValueError:
            output_format = defaults.output_format

        root_env = get("EDA_ROOT_DIR")
        root_dir = Path(root_env) if root_env else defaults.root_dir
        knowledge_env = get("EDA_KNOWLEDGE_PATH")
        knowledge_path = Path(knowledge_env) if knowledge_env else defaults.knowledge_path
        report_env = get("EDA_REPORT_SCHEMA_PATH")
        report_schema_path = Path(report_env) if report_env else defaults.report_schema_path

        cats = _split_env_from(env, "EDA_ARXIV_CATS")
        urls = _split_env_from(env, "EDA_SOURCE_URLS")
        keywords = _split_env_from(env, "EDA_DOMAIN_KEYWORDS")

        return cls(
            skill_slug=get("EDA_SKILL_SLUG") or defaults.skill_slug,
            skill_version=get("EDA_SKILL_VERSION") or defaults.skill_version,
            skill_id=_coerce_int(env.get("EDA_SKILL_ID"), defaults.skill_id),
            cluster=get("EDA_CLUSTER") or defaults.cluster,
            root_dir=root_dir,
            knowledge_path=knowledge_path,
            report_schema_path=report_schema_path,
            sample_data_dir=defaults.sample_data_dir,
            log_level=log_level_enum,
            log_format=defaults.log_format,
            output_format=output_format,
            arxiv_categories=cats or defaults.arxiv_categories,
            source_urls=urls or defaults.source_urls,
            domain_keywords=keywords or defaults.domain_keywords,
            recency_horizon_years=_coerce_int(
                env.get("EDA_RECENCY_HORIZON"), defaults.recency_horizon_years
            ),
            min_relevance_score=_coerce_float(
                env.get("EDA_MIN_RELEVANCE"), defaults.min_relevance_score
            ),
            max_abstract_length=_coerce_int(
                env.get("EDA_MAX_ABSTRACT"), defaults.max_abstract_length
            ),
            llm=LLMSettings.from_env(),
            thresholds=StatisticalThresholds.from_env(),
            flags=FeatureFlags.from_env(),
        )

    def with_overrides(self, **kwargs: Any) -> Settings:
        """Return a new :class:`Settings` with the given fields replaced."""
        return replace(self, **kwargs)

    def configure_logging(self) -> logging.Logger:
        """Configure the root logger from these settings; idempotent."""
        logging.basicConfig(level=self.log_level.value, format=self.log_format)
        return logging.getLogger(self.skill_slug)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached, environment-derived :class:`Settings`."""
    return Settings.from_env()

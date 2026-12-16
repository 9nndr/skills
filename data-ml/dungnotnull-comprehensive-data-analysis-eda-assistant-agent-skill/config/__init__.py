"""Type-safe configuration and skill-registry layer for the Comprehensive Data
Analysis & EDA Assistant skill.

Public exports keep imports stable across the package:

    from config import Settings, get_settings
    from config import StatisticalThresholds, FeatureFlags, LLMSettings, LogLevel
    from config import SkillRegistry, SkillRecord, get_registry
"""

from __future__ import annotations

from config.settings import (
    FeatureFlags,
    LLMSettings,
    LogLevel,
    OutputFormat,
    Settings,
    StatisticalThresholds,
    get_settings,
)
from config.skill_registry import (
    QualityGate,
    SkillRecord,
    SkillRegistry,
    SkillRegistryError,
    get_registry,
)

__all__ = [
    "FeatureFlags",
    "LLMSettings",
    "LogLevel",
    "OutputFormat",
    "QualityGate",
    "Settings",
    "SkillRecord",
    "SkillRegistry",
    "SkillRegistryError",
    "StatisticalThresholds",
    "get_registry",
    "get_settings",
]

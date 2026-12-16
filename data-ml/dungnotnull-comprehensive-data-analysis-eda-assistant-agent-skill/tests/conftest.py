"""Shared pytest fixtures for the EDA skill test suite."""

from __future__ import annotations

import warnings
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from config import get_settings
from tools.event_bus import NullEventBus

ROOT = Path(__file__).resolve().parent.parent
warnings.filterwarnings("ignore")


@pytest.fixture(autouse=True)
def _reset_settings_cache():
    """Each test starts with a fresh settings cache so env overrides leak-free."""
    from config import settings as settings_module

    settings_module.get_settings.cache_clear()
    yield
    settings_module.get_settings.cache_clear()


@pytest.fixture
def settings(tmp_path):
    """A Settings instance pointing knowledge/schema paths at a temp dir."""
    s = get_settings()
    return replace(
        s,
        knowledge_path=tmp_path / "brain.md",
        report_schema_path=ROOT / "assets" / "eda-report-schema.json",
    )


@pytest.fixture
def quiet_bus():
    return NullEventBus()


@pytest.fixture
def rng():
    return np.random.default_rng(42)


@pytest.fixture
def numeric_df(rng):
    """A numeric dataset with a strong linear relationship and outliers."""
    x = rng.normal(50, 10, size=100)
    y = 2.0 * x + rng.normal(0, 3, size=100)
    y[5] += 80
    y[80] += 80
    return pd.DataFrame({"row_id": range(1, 101), "x": x, "y": y, "z": rng.normal(0, 5, size=100)})


@pytest.fixture
def mixed_df(rng):
    """Mixed-type dataset with missingness, an identifier, imbalance, datetime."""
    income = rng.normal(50000, 15000, size=120).astype(float)
    income[::17] = np.nan
    income[5] = 300000.0
    return pd.DataFrame(
        {
            "customer_id": range(1, 121),
            "age": rng.integers(18, 70, size=120).astype(float),
            "income": income,
            "score": rng.normal(75, 10, size=120),
            "city": rng.choice(["NY", "LA", "SF", "Chicago", "NY", "NY", "NY"], size=120),
            "active": rng.choice([True, False], size=120),
            "joined": pd.date_range("2022-01-01", periods=120, freq="D"),
        }
    )


@pytest.fixture
def categorical_df(rng):
    return pd.DataFrame(
        {
            "rating": rng.choice(["poor", "fair", "good", "good", "good", "excellent"], size=80),
            "region": rng.choice(["north", "south", "east", "west", "north", "north"], size=80),
            "channel": rng.choice(["web", "app", "store", "web", "web"], size=80),
        }
    )


@pytest.fixture
def empty_df():
    return pd.DataFrame()


@pytest.fixture
def constant_df():
    return pd.DataFrame({"c": [7] * 50, "s": ["x"] * 50})


@pytest.fixture
def all_missing_df():
    return pd.DataFrame({"a": [np.nan] * 20, "b": [np.nan] * 20})


@pytest.fixture
def registry():
    from config.skill_registry import SkillRegistry

    return SkillRegistry.load_manifest(ROOT / "assets" / "skill-registry.json")


@pytest.fixture
def valid_artifact(mixed_df, settings):
    from tools.pipeline import run_eda

    return run_eda(mixed_df, name="test", source="fixture", settings=settings)

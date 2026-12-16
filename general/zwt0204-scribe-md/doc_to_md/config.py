#!/usr/bin/env python3
"""Load Scribe MD settings from a config file, environment variables, and CLI flags.

Precedence (later wins): built-in defaults < config file < environment < CLI.
"""
from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path
from typing import Any, Mapping

DEFAULT_MINERU_BASE_URL = "https://mineru.net"
DEFAULT_UPLOAD_FIELD = "upload"
DEFAULT_LLM_BASE_URL = "https://api.openai.com/v1"
DEFAULT_LLM_MODEL = "gpt-4o-mini"

_CONFIG_FILENAMES = (
    "scribe-md.toml",
    "scribe-md.json",
    "doc-to-md.toml",
    "doc-to-md.json",
)
_CONFIG_DIRNAMES = ("scribe-md", "doc-to-md")
_ENV_CONFIG = "DOC_TO_MD_CONFIG"
_ENV_CONFIG_ALIASES = ("SCRIBE_MD_CONFIG", "DOC_TO_MD_CONFIG")


@dataclass(frozen=True)
class Settings:
    mineru_api_key: str = ""
    mineru_base_url: str = DEFAULT_MINERU_BASE_URL
    llm_api_key: str = ""
    llm_base_url: str = DEFAULT_LLM_BASE_URL
    llm_model: str = DEFAULT_LLM_MODEL
    upload_url: str = ""
    upload_auth: str = ""
    upload_scene: str = ""
    upload_field: str = DEFAULT_UPLOAD_FIELD
    whisper_model: str = "base"

    def mineru_configured(self) -> bool:
        return bool(self.mineru_api_key.strip())

    def llm_configured(self) -> bool:
        return bool(self.llm_api_key.strip() and self.llm_base_url.strip() and self.llm_model.strip())

    def upload_configured(self) -> bool:
        return bool(self.upload_url.strip())


def peek_config_path(argv: list[str] | None = None) -> str | None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config")
    args, _ = parser.parse_known_args(argv)
    return args.config


def add_config_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--config",
        default=os.environ.get("SCRIBE_MD_CONFIG") or os.environ.get(_ENV_CONFIG, ""),
        help="path to scribe-md.toml / doc-to-md.toml (overrides SCRIBE_MD_CONFIG)",
    )


def add_upload_arguments(parser: argparse.ArgumentParser, settings: Settings) -> None:
    parser.add_argument(
        "--upload-media",
        action="store_true",
        help="upload extracted local media and rewrite Markdown links to the returned URLs",
    )
    parser.add_argument("--upload-url", default=settings.upload_url, help="media upload endpoint (or DOC_TO_MD_UPLOAD_URL)")
    parser.add_argument("--upload-auth", default=settings.upload_auth, help="optional Authorization header")
    parser.add_argument("--upload-scene", default=settings.upload_scene, help="optional scene header")
    parser.add_argument("--upload-field", default=settings.upload_field, help="multipart field name (default: upload)")
    parser.add_argument("--upload-retries", type=int, default=3)


def add_llm_arguments(parser: argparse.ArgumentParser, settings: Settings) -> None:
    parser.add_argument("--llm-api-key", default=settings.llm_api_key, help="OpenAI-compatible API key for --image-analysis llm")
    parser.add_argument("--llm-base-url", default=settings.llm_base_url, help="OpenAI-compatible base URL, e.g. https://api.openai.com/v1")
    parser.add_argument("--llm-model", default=settings.llm_model, help="vision-capable chat model id")


def add_mineru_arguments(parser: argparse.ArgumentParser, settings: Settings, *, with_extract_flags: bool = False) -> None:
    parser.add_argument("--mineru-api-key", default=settings.mineru_api_key, help="MinerU API token (or MINERU_API_KEY)")
    parser.add_argument("--mineru-base-url", default=settings.mineru_base_url, help="MinerU API origin (or MINERU_BASE_URL)")
    if with_extract_flags:
        parser.add_argument("--mineru-model", choices=["vlm", "pipeline", "MinerU-HTML"], default="vlm")
        parser.add_argument("--mineru-language", default="ch")
        parser.add_argument("--mineru-ocr", action="store_true")


def settings_from_namespace(args: Any, base: Settings | None = None) -> Settings:
    current = base or load_settings(getattr(args, "config", None) or None)
    updates: dict[str, Any] = {}
    mapping = {
        "mineru_api_key": "mineru_api_key",
        "mineru_base_url": "mineru_base_url",
        "llm_api_key": "llm_api_key",
        "llm_base_url": "llm_base_url",
        "llm_model": "llm_model",
        "upload_url": "upload_url",
        "upload_auth": "upload_auth",
        "upload_scene": "upload_scene",
        "upload_field": "upload_field",
        "whisper_model": "whisper_model",
    }
    for attr, field_name in mapping.items():
        if hasattr(args, attr):
            value = getattr(args, attr)
            if value is not None:
                updates[field_name] = str(value)
    return replace(current, **updates) if updates else current


def load_settings(
    config_path: str | Path | None = None,
    environ: Mapping[str, str] | None = None,
) -> Settings:
    env = os.environ if environ is None else environ
    settings = Settings()
    path = _resolve_config_path(config_path, env)
    if path is not None:
        settings = _merge_mapping(settings, _read_config_file(path))
    settings = _merge_mapping(settings, _env_mapping(env))
    return settings


def as_public_dict(settings: Settings) -> dict[str, Any]:
    data = asdict(settings)
    if data.get("mineru_api_key"):
        data["mineru_api_key"] = "***"
    if data.get("llm_api_key"):
        data["llm_api_key"] = "***"
    if data.get("upload_auth"):
        data["upload_auth"] = "***"
    return data


def _resolve_config_path(config_path: str | Path | None, env: Mapping[str, str]) -> Path | None:
    candidates: list[Path] = []
    if config_path:
        candidates.append(Path(config_path).expanduser())
    else:
        for key in _ENV_CONFIG_ALIASES:
            if env.get(key, "").strip():
                candidates.append(Path(env[key]).expanduser())
                break
        else:
            cwd = Path.cwd()
            for name in _CONFIG_FILENAMES:
                candidates.append(cwd / name)
            xdg = Path(env.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
            for dirname in _CONFIG_DIRNAMES:
                config_home = xdg / dirname
                for name in ("config.toml", "config.json", *_CONFIG_FILENAMES):
                    candidates.append(config_home / name)
    for path in candidates:
        if path.is_file():
            return path
    if config_path:
        raise FileNotFoundError("config file not found: " + str(config_path))
    return None


def _read_config_file(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError("invalid JSON config " + str(path) + ": " + str(exc)) from exc
        return _flatten_config(raw)
    if suffix == ".toml":
        return _flatten_config(_load_toml(path))
    raise ValueError("unsupported config format: " + str(path) + " (use .toml or .json)")


def _load_toml(path: Path) -> dict[str, Any]:
    try:
        import tomllib
    except ImportError:
        try:
            import tomli as tomllib  # type: ignore
        except ImportError as exc:
            raise ValueError("TOML config requires Python 3.11+ or the tomli package") from exc
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    if not isinstance(data, dict):
        raise ValueError("TOML config must be a table: " + str(path))
    return data


def _flatten_config(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("config file must contain an object/table")
    sections = {
        "mineru": ("api_key", "base_url"),
        "llm": ("api_key", "base_url", "model"),
        "upload": ("url", "auth", "scene", "field"),
        "whisper": ("model",),
    }
    aliases = {
        ("mineru", "api_key"): "mineru_api_key",
        ("mineru", "base_url"): "mineru_base_url",
        ("llm", "api_key"): "llm_api_key",
        ("llm", "base_url"): "llm_base_url",
        ("llm", "model"): "llm_model",
        ("upload", "url"): "upload_url",
        ("upload", "auth"): "upload_auth",
        ("upload", "scene"): "upload_scene",
        ("upload", "field"): "upload_field",
        ("whisper", "model"): "whisper_model",
    }
    out: dict[str, Any] = {}
    allowed = {item.name for item in fields(Settings)}
    for key, value in raw.items():
        if key in sections and isinstance(value, dict):
            for inner_key, inner_value in value.items():
                mapped = aliases.get((key, inner_key))
                if mapped:
                    out[mapped] = inner_value
            continue
        if key in allowed:
            out[key] = value
    return out


def _env_mapping(env: Mapping[str, str]) -> dict[str, str]:
    mapping = {
        "mineru_api_key": ("MINERU_API_KEY",),
        "mineru_base_url": ("MINERU_BASE_URL", "DOC_TO_MD_MINERU_BASE_URL"),
        "llm_api_key": ("DOC_TO_MD_LLM_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY"),
        "llm_base_url": ("DOC_TO_MD_LLM_BASE_URL", "LLM_BASE_URL", "OPENAI_BASE_URL"),
        "llm_model": ("DOC_TO_MD_LLM_MODEL", "LLM_MODEL", "OPENAI_MODEL"),
        "upload_url": ("DOC_TO_MD_UPLOAD_URL", "BI_UPLOAD_URL"),
        "upload_auth": ("DOC_TO_MD_UPLOAD_AUTH", "BI_UPLOAD_AUTH"),
        "upload_scene": ("DOC_TO_MD_UPLOAD_SCENE", "BI_UPLOAD_SCENE"),
        "upload_field": ("DOC_TO_MD_UPLOAD_FIELD", "BI_UPLOAD_FIELD"),
        "whisper_model": ("WHISPER_MODEL",),
    }
    out: dict[str, str] = {}
    for field_name, keys in mapping.items():
        for key in keys:
            if key in env:
                out[field_name] = env[key]
                break
    return out


def _merge_mapping(settings: Settings, values: Mapping[str, Any]) -> Settings:
    if not values:
        return settings
    allowed = {item.name for item in fields(Settings)}
    updates = {}
    for key, value in values.items():
        if key not in allowed or value is None:
            continue
        text = str(value).strip() if isinstance(value, str) or key.endswith(("_key", "_url", "_auth", "_scene", "_field", "_model")) else value
        updates[key] = text if isinstance(text, str) else str(value)
    return replace(settings, **updates) if updates else settings

"""Modular skill registry for the Comprehensive Data Analysis & EDA Assistant.

The registry implements a *skill-registry pattern*: each capability (main
orchestrator, chain-of-thought router, specialized sub-agents) is described by a
:class:`SkillRecord` carrying its metadata, input/output JSON schemas,
declared dependencies, and quality gates. The registry:

1. **registers** skills from a manifest (``assets/skill-registry.json``),
2. **resolves** a skill by name and validates it conforms to the registry
   schema (``assets/skill-registry-schema.json``),
3. derives an **execution order** from declared dependencies (topological
   resolution) so the harness can invoke sub-agents in the right sequence,
4. exposes the input/output JSON schemas the harness uses to validate each
   stage's payload before and after execution.

The registry is deliberately *runtime-only* (no LLM calls); it is deterministic
and unit-testable.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SKILL_KINDS = ("orchestrator", "router", "sub-agent", "tool", "hook")
REGISTRY_SCHEMA_VERSION = "eda-skill-registry/v1"


@dataclass(frozen=True)
class QualityGate:
    """A non-skippable quality check enforced by a skill."""

    description: str
    mandatory: bool = True


@dataclass(frozen=True)
class SkillRecord:
    """A single registered skill/sub-agent/tool/hook."""

    name: str
    description: str
    kind: str
    path: str
    role: str
    inputs_schema: Mapping[str, Any] = field(default_factory=dict)
    outputs_schema: Mapping[str, Any] = field(default_factory=dict)
    depends_on: Sequence[str] = field(default_factory=tuple)
    quality_gates: Sequence[QualityGate] = field(default_factory=tuple)
    enabled: bool = True

    @property
    def dependencies(self) -> Sequence[str]:
        return self.depends_on

    def to_manifest_entry(self) -> dict[str, Any]:
        d = asdict(self)
        d["depends_on"] = list(self.depends_on)
        d["inputs_schema"] = dict(self.inputs_schema)
        d["outputs_schema"] = dict(self.outputs_schema)
        d["quality_gates"] = [
            {"description": g.description, "mandatory": g.mandatory} for g in self.quality_gates
        ]
        return d


class SkillRegistryError(ValueError):
    """Raised when a skill record or manifest is invalid."""


def _is_mapping(value: Any) -> bool:
    return isinstance(value, Mapping)


def validate_skill_record(record: Any) -> list[str]:
    """Return validation errors for a :class:`SkillRecord`-like mapping.

    Empty list means valid. Mirrors the JSON schema in
    ``assets/skill-registry-schema.json``.
    """
    errors: list[str] = []
    if not _is_mapping(record):
        return ["Skill record must be a JSON object"]

    for field_name in ("name", "description", "kind", "path", "role"):
        value = record.get(field_name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"Skill record missing non-empty string field: {field_name}")

    kind = record.get("kind")
    if kind not in SKILL_KINDS:
        errors.append(f"Invalid kind {kind!r}; expected one of {SKILL_KINDS}")

    depends_on = record.get("depends_on", [])
    if not isinstance(depends_on, (list, tuple)) or not all(isinstance(x, str) for x in depends_on):
        errors.append("depends_on must be a list of strings")

    inputs_schema = record.get("inputs_schema", {})
    if not _is_mapping(inputs_schema):
        errors.append("inputs_schema must be a JSON object")

    outputs_schema = record.get("outputs_schema", {})
    if not _is_mapping(outputs_schema):
        errors.append("outputs_schema must be a JSON object")

    gates = record.get("quality_gates", [])
    if not isinstance(gates, list):
        errors.append("quality_gates must be a list")
    else:
        for i, gate in enumerate(gates):
            if not _is_mapping(gate):
                errors.append(f"quality_gates[{i}] must be an object")
                continue
            desc = gate.get("description")
            if not isinstance(desc, str) or not desc.strip():
                errors.append(f"quality_gates[{i}].description must be non-empty string")
            mandatory = gate.get("mandatory", True)
            if not isinstance(mandatory, bool):
                errors.append(f"quality_gates[{i}].mandatory must be boolean")

    enabled = record.get("enabled", True)
    if not isinstance(enabled, bool):
        errors.append("enabled must be a boolean")

    return errors


def _record_from_mapping(data: Mapping[str, Any]) -> SkillRecord:
    gates = [
        QualityGate(
            description=g["description"],
            mandatory=g.get("mandatory", True),
        )
        for g in data.get("quality_gates", [])
    ]
    return SkillRecord(
        name=data["name"],
        description=data["description"],
        kind=data["kind"],
        path=data["path"],
        role=data["role"],
        inputs_schema=dict(data.get("inputs_schema", {})),
        outputs_schema=dict(data.get("outputs_schema", {})),
        depends_on=tuple(data.get("depends_on", [])),
        quality_gates=tuple(gates),
        enabled=bool(data.get("enabled", True)),
    )


class SkillRegistry:
    """In-memory registry of skills, with resolution and execution ordering."""

    def __init__(self) -> None:
        self._records: dict[str, SkillRecord] = {}

    # -- registration -----------------------------------------------------
    def register(self, record: SkillRecord) -> SkillRegistry:
        errors = validate_skill_record(record.to_manifest_entry())
        if errors:
            raise SkillRegistryError(f"Invalid skill record {record.name!r}: {'; '.join(errors)}")
        self._records[record.name] = record
        return self

    def register_many(self, records: Iterable[SkillRecord]) -> SkillRegistry:
        for record in records:
            self.register(record)
        return self

    # -- resolution -------------------------------------------------------
    def resolve(self, name: str) -> SkillRecord:
        if name not in self._records:
            raise SkillRegistryError(f"Unknown skill: {name!r}")
        record = self._records[name]
        if not record.enabled:
            raise SkillRegistryError(f"Skill {name!r} is disabled")
        return record

    def list_skills(self, kind: str | None = None) -> list[SkillRecord]:
        if kind is not None and kind not in SKILL_KINDS:
            raise SkillRegistryError(f"Invalid kind filter: {kind!r}")
        return [r for r in self._records.values() if (kind is None or r.kind == kind) and r.enabled]

    def __contains__(self, name: object) -> bool:
        return isinstance(name, str) and name in self._records

    def __len__(self) -> int:
        return len(self._records)

    # -- execution ordering ----------------------------------------------
    def execution_order(self, root: str) -> list[str]:
        """Return a dependency-respecting order starting from ``root``.

        Uses iterative DFS so missing or cyclic dependencies raise
        :class:`SkillRegistryError` instead of infinite recursion.
        """
        if root not in self._records:
            raise SkillRegistryError(f"Unknown root skill: {root!r}")

        order: list[str] = []
        state: dict[str, str] = {}  # name -> "visiting" | "done"

        stack: list[tuple[str, bool]] = [(root, False)]
        while stack:
            name, processed = stack.pop()
            if name in state and state[name] == "done":
                continue
            if processed:
                state[name] = "done"
                order.append(name)
                continue
            if state.get(name) == "visiting":
                raise SkillRegistryError(f"Cyclic dependency detected at {name!r}")
            state[name] = "visiting"
            record = self._records.get(name)
            if record is None:
                raise SkillRegistryError(f"Unknown dependency: {name!r}")
            stack.append((name, True))
            for dep in record.depends_on:
                if dep not in self._records:
                    raise SkillRegistryError(f"Skill {name!r} depends on unknown skill {dep!r}")
                if state.get(dep) != "done":
                    stack.append((dep, False))
        return order

    def all_quality_gates(self) -> list[tuple[str, QualityGate]]:
        """Return (skill_name, gate) pairs for every registered skill."""
        pairs: list[tuple[str, QualityGate]] = []
        for record in self._records.values():
            for gate in record.quality_gates:
                pairs.append((record.name, gate))
        return pairs

    # -- manifest I/O -----------------------------------------------------
    @classmethod
    def load_manifest(cls, path: str | Path) -> SkillRegistry:
        """Load and register skills from a manifest JSON file.

        Validates the manifest envelope (schema_version + skills array) and
        every record before registering, so a malformed manifest raises before
        any partial registration.
        """
        path = Path(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        errors = validate_manifest(data)
        if errors:
            raise SkillRegistryError(f"Invalid manifest {path}: {'; '.join(errors)}")
        registry = cls()
        for entry in data["skills"]:
            registry.register(_record_from_mapping(entry))
        return registry

    def to_manifest(self) -> dict[str, Any]:
        return {
            "schema_version": REGISTRY_SCHEMA_VERSION,
            "skills": [r.to_manifest_entry() for r in self._records.values()],
        }


def validate_manifest(data: Any) -> list[str]:
    """Validate a registry manifest mapping; empty list means valid."""
    errors: list[str] = []
    if not _is_mapping(data):
        return ["Manifest must be a JSON object"]
    version = data.get("schema_version")
    if version != REGISTRY_SCHEMA_VERSION:
        errors.append(f"schema_version must be {REGISTRY_SCHEMA_VERSION!r}, got {version!r}")
    skills = data.get("skills")
    if not isinstance(skills, list) or not skills:
        errors.append("skills must be a non-empty list")
        return errors
    names: set[str] = set()
    for i, entry in enumerate(skills):
        rec_errors = validate_skill_record(entry)
        for err in rec_errors:
            errors.append(f"skills[{i}]: {err}")
        if _is_mapping(entry):
            name = entry.get("name")
            if isinstance(name, str):
                if name in names:
                    errors.append(f"skills[{i}]: duplicate name {name!r}")
                names.add(name)
    return errors


_REGISTRY: SkillRegistry | None = None


def get_registry() -> SkillRegistry:
    """Return the lazily-loaded global registry (from the default manifest)."""
    global _REGISTRY
    if _REGISTRY is None:
        from config import get_settings

        manifest = get_settings().root_dir / "assets" / "skill-registry.json"
        _REGISTRY = SkillRegistry.load_manifest(manifest)
    return _REGISTRY

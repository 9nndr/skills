# Architecture Diagram — Comprehensive Data Analysis & EDA Assistant

## High-level flow

```
            User request (tabular dataset + optional focus)
                              |
                              v
                  +-------------------------+
                  |  SKILL.md (registry doc) |  <- registers, resolves, validates skills
                  +-------------------------+
                              |
                              v
                  +-------------------------+        emits plan + column profiles
                  | main.md (orchestrator)  |
                  +-------------------------+
                              |
            +-----------------+------------------+
            |                                    |
            v                                    v
   +----------------+                  +----------------------+
   | eda-router     |  CoT reasoning   | LifecycleHooks +     |
   | (router)       |  -> plan         | EventBus (state sync)|
   +----------------+                  +----------------------+
            |
            | deterministic execution plan (respects dependencies)
            v
  +-------------------------------------------------------------+
  | Specialized sub-agents (each maps to a Python tool handler)|
  |                                                             |
  |  sub-descriptive-statistics  -> tools/statistical_engine.py|
  |  sub-missing-data-diagnostics-> tools/missing_data.py      |
  |  sub-outlier-detection       -> tools/outlier_detection.py  |
  |  sub-relationship-discovery   -> tools/relationship_tests.py |
  |  sub-visualization-selector  -> tools/visualization_selector.py
  |  sub-data-quality-flagging   -> tools/data_quality.py      |
  |  sub-report-synthesis        -> tools/pipeline.py          |
  +-------------------------------------------------------------+
            |
            v
   +---------------------------+     validate (schema + semantic)
   | sub-report-synthesis      | --------------------------------.
   +---------------------------+                                 v
            |                                    +-----------------------------+
            |  devil's-advocate + quality gates  | eda-report-artifact/v1 JSON |
            +----------------------------------> +-----------------------------+
                                                 (consumable by downstream skills)
```

## Skill registry resolution (Mermaid)

```mermaid
graph TD
    Reg[SKILL.md + assets/skill-registry.json]
    Reg --> Main[comprehensive-data-analysis orchestrator]
    Main --> Router[eda-router]
    Main --> DS[sub-descriptive-statistics]
    Main --> MD[sub-missing-data-diagnostics]
    Main --> OD[sub-outlier-detection]
    Main --> RD[sub-relationship-discovery]
    Main --> VS[sub-visualization-selector]
    Main --> DQ[sub-data-quality-flagging]
    Main --> RS[sub-report-synthesis]
    MD --> DS
    OD --> DS
    RD --> DS
    VS --> DS
    VS --> RD
    DQ --> DS
    DQ --> MD
    DQ --> RD
    RS --> DS
    RS --> MD
    RS --> OD
    RS --> RD
    RS --> VS
    RS --> DQ
```

## Config & graceful degradation

```
config/settings.py  -- env vars, LLM params, statistical thresholds, feature flags
config/skill_registry.py -- registration / resolution / execution ordering / validation
tools/event_bus.py -- structured lifecycle & state events (NullEventBus when disabled)
tools/hooks.py     -- pre/post hooks, StateStore, abort-on-gate-failure
Feature flags: enable_isolation_forest, enable_web_search, enable_visualization_render,
              enable_knowledge_updater, enable_chain_of_thought_router,
              strict_quality_gates, emit_events, graceful_llm_fallback
```

Every stage emits events; every tool degrades gracefully (offline knowledge
updater, disabled Isolation Forest, unavailable matplotlib) and never silently
drops a result -- it surfaces a note instead.

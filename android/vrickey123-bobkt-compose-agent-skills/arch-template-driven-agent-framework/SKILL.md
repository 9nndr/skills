---
name: arch-template-driven-agent-framework
description: Orchestrate template-driven AI coding agents for Android and Compose, scaffolding features from Foo templates, enforcing token sipping, and verifying Return Zero invariants.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
    - Agent Framework
    - Scaffolding
    - Token Sipping
    - Semantic Kernel
    - AutoGen
    - Verification Checklist
---

# Architecture: Template-Driven Agent Framework

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Agent Personas | Planner (scopes triad DAG), Scaffolder (binds templates), Verifier (invariant audit gate). |
| Token Sipping Protocol | Context escalation ladder (L0 metadata $\rightarrow$ L1 template $\rightarrow$ L2 mermaid $\rightarrow$ L3 doc). |
| Bottom-Up Scaffolding | 6-stage generation (Core $\rightarrow$ API $\rightarrow$ Data $\rightarrow$ UI $\rightarrow$ App $\rightarrow$ Gradle Sync). |
| Foo Templates | Canonical parameterizable abstractions grounded in human-audited assets. |
| Invariant Verification | Automated AST and script checks enforcing 8 Return Zero architecture rules. |
| Pattern Routing Guardrail | Default to Pattern 1 (Shared Item); opt-in to Pattern 2 (Dedicated Detail) only on explicit prompt. |

## Core Rules & Guardrails

1. **Template Grounding**: Never generate Android architecture from unconstrained LLM memory; ground all code in human-audited `*Template.md` assets.
2. **Bottom-Up Generation Order**: Scaffolding must proceed in bottom-up DAG order (Core $\rightarrow$ API $\rightarrow$ Data $\rightarrow$ UI $\rightarrow$ App $\rightarrow$ Gradle Sync) to satisfy compiler symbol resolution.
3. **Domain Purity**: All classes in `:feature:*-api` MUST contain zero Android SDK imports (`android.*`, Compose, Room).
4. **Token Sipping Protocol**: Fetch context hierarchically (L0 Frontmatter $\rightarrow$ L1 Templates $\rightarrow$ L2 Diagrams $\rightarrow$ L3 Specs) to eliminate context rot.
5. **Pattern 2 Opt-In Guardrail**: Default to Pattern 1 (Shared Item Model); activate Pattern 2 dedicated detail templates only when explicitly requested.
6. **AppNavHost Registration**: Every new feature UI module MUST have a NavGraph entry in `AppNavHost` following `NavHostNestedNavGraphTemplate.md`.

## Token Spend & Efficiency Benchmark

Empirical comparisons between template-driven scaffolding (`bobkt`) and unbounded autonomous agent generation (measured across 11 modules, 79 Kotlin/Gradle/XML files, 2,734 lines of code, and 100% test pass rate):

| Metric Category | With `bobkt` Templates *(Actual Session)* | Without Templates *(Autonomous LLM Estimate)* | Impact / Factor |
| :--- | :---: | :---: | :---: |
| **Model Generation Tokens** *(Code, Edits, Reasoning)* | **~29,260** | **~90,000 – 160,000** | **~3x – 5.5x increase** |
| **Tool Outputs Ingested** *(Gradle logs, file reads)* | **~120,985** *(24 Gradle runs)* | **~450,000 – 750,000** *(60–80+ Gradle runs)* | **~4x – 6x increase** |
| **Total Unique Token Footprint** | **~150,245 tokens** | **~540,000 – 910,000 tokens** | **~72% – 83% Savings** with `bobkt` |
| **Model Turns / Agent Iterations** | **187 turns** | **350 – 500+ turns** | **~2x – 3x more steps** |
| **Cumulative API Context Tokens** | **~16.4 Million** | **~50 – 90+ Million** | High risk of context blowout |

> [!NOTE]
> **Single-Feature Script vs Full Infrastructure Scaffolding**:
> When executing a single isolated feature pass on an already-configured project, the ideal Token Sipping target is **~2,745 tokens**. In full multi-module greenfield scaffolding (building 7 core modules, 4 feature modules, and resolving Gradle/Hilt compilation DAGs), real-world spend scales to **~150k unique tokens**, still delivering **~72%–83% token savings** over unconstrained generation.

## Code Templates & Assets

- [flowchart_six_stage_compilation_workflow.md](assets/flowchart_six_stage_compilation_workflow.md): Mermaid flowchart of the 6-stage bottom-up compilation DAG.
- [AgentOrchestrationWorkflow.md](assets/AgentOrchestrationWorkflow.md): Mermaid sequence and flowchart diagrams.
- [FeatureScaffoldingPromptTemplate.md](assets/FeatureScaffoldingPromptTemplate.md): Scaffolder Agent prompt template.
- [ArchitectureVerificationPromptTemplate.md](assets/ArchitectureVerificationPromptTemplate.md): Verifier Agent semantic audit prompt.
- [SemanticKernelSkillConfigTemplate.md](assets/SemanticKernelSkillConfigTemplate.md): Semantic Kernel and AutoGen configuration schemas.

## Executable Scripts

- [scaffold_feature.py](scripts/scaffold_feature.py): Python CLI utility for automated, deterministic `Foo` template instantiation.

## References

- [Template-Driven Agent Framework Documentation](references/documentation.md)
- [arch-mobile-system-design](../arch-mobile-system-design/SKILL.md)
- [arch-multi-module-project-structure](../arch-multi-module-project-structure/SKILL.md)

## Trigger Phrases

- "template-driven agent framework", "scaffold feature", "Foo templates"
- "token sipping protocol", "architecture verification checklist", "bottom-up scaffolding"

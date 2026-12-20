# Semantic Kernel & AutoGen Skill Configuration Template

This asset defines the standardized configuration files enabling Microsoft Semantic Kernel and Microsoft AutoGen agents to consume and execute Return Zero template-driven skills for Android.

---

## 1. Semantic Kernel Function Configuration (`config.json`)

```json
{
  "schema": 1,
  "description": "Scaffolds a complete Android feature triad (API, Data, UI) bottom-up from lowest level up (Core -> Feature-API -> Feature-Data -> Feature UI -> App -> Gradle Sync) conforming to Return Zero Clean Architecture and Foo template abstractions.",
  "type": "completion",
  "completion": {
    "max_tokens": 4096,
    "temperature": 0.1,
    "top_p": 0.95,
    "presence_penalty": 0.0,
    "frequency_penalty": 0.0,
    "stop_sequences": [
      "[END_FEATURE_GENERATION]"
    ]
  },
  "input": {
    "parameters": [
      {
        "name": "featureNamePascal",
        "description": "PascalCase name of the feature entity (e.g., Article, Podcast, Bookmark)",
        "defaultValue": "Article"
      },
      {
        "name": "featureNameKebab",
        "description": "kebab-case name for Gradle modules (e.g., article, podcast, bookmark)",
        "defaultValue": "article"
      },
      {
        "name": "packageRoot",
        "description": "Root package name for the feature (e.g., com.example.fooapp.feature.article)",
        "defaultValue": "com.example.fooapp.feature.article"
      },
      {
        "name": "fieldsJson",
        "description": "JSON serialized array of domain entity fields",
        "defaultValue": "[{\"name\": \"title\", \"type\": \"String\"}]"
      }
    ]
  }
}
```

---

## 2. AutoGen Multi-Agent ConversableAgent Configuration (`autogen_agent_config.json`)

```json
{
  "agents": [
    {
      "name": "ArchitecturePlanner",
      "system_message": "You are the Architecture Planner Agent. You review user feature requests, verify module boundaries, design the Gradle triad (:feature:foo-list-api, :feature:foo-list-data, :feature:foo-list), establish the bottom-up compilation DAG, and instruct the Scaffolder Agent on template instantiation.",
      "llm_config": {
        "model": "gpt-4o",
        "temperature": 0.2
      }
    },
    {
      "name": "AndroidScaffolder",
      "system_message": "You are the Android Scaffolder Agent. You read canonical Foo templates and generate concrete Kotlin Compose implementations strictly in 6-stage bottom-up order (Core -> Feature-API -> Feature-Data -> Feature UI -> App -> Gradle Sync). You NEVER produce placeholder code and strictly follow UDF contracts.",
      "llm_config": {
        "model": "gpt-4o",
        "temperature": 0.1
      }
    },
    {
      "name": "ArchitectureVerifier",
      "system_message": "You are the Architecture Verifier Agent. You audit generated code against the 7 Return Zero guardrails: Domain Purity, Single Root Scaffold, WhileSubscribed(5_000), Three-Model Separation, Atomic Outbox, Cross-Feature Decoupling, and Primitive Nav Serialization. You emit a structured PASS/FAIL report.",
      "llm_config": {
        "model": "gpt-4o",
        "temperature": 0.0
      }
    }
  ],
  "orchestration": {
    "type": "sequential",
    "workflow": [
      "ArchitecturePlanner",
      "AndroidScaffolder",
      "ArchitectureVerifier"
    ],
    "max_consecutive_auto_reply": 3
  }
}
```

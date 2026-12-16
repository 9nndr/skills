# AVM — Copilot CLI Skills & Agent (Terraform)

A set of [GitHub Copilot CLI](https://github.com/github/copilot-cli) skills and a companion agent for building, migrating, and maintaining [Azure Verified Modules](https://aka.ms/AVM) in **Terraform**.

> **Not an official Microsoft or AVM product.** This is a community resource that points Copilot at the canonical AVM specifications so the model stops paraphrasing them from memory and so contributors have a consistent, AzAPI-first authoring assistant.

## The Headline Rule

**AVM Terraform modules MUST use the [AzAPI provider](https://registry.terraform.io/providers/Azure/azapi/latest).** The AzureRM provider is permitted only under the narrow [TFFR3](https://azure.github.io/Azure-Verified-Modules/spec/TFFR3) exception (e.g. data-plane resources with no AzAPI equivalent). This agent and the `avm-tf-azapi` skill make that loud and unambiguous, and the skill teaches the migration pattern for existing AzureRM-based modules.

## What's in here

### Agent

| File | Purpose |
|---|---|
| `agents/avm-tf.agent.md` | "AVM Terraform Expert" persona. Standing context (AzAPI-first, 0.x.y pre-GA versioning, MIT, standard interfaces, modtm telemetry on by default), routing table to the skills, authoritative-source allow-list. |

### Skills

Eleven skills, each scoped tightly to one part of the AVM Terraform specification so they trigger precisely on the right kinds of question:

| Skill | Triggers on |
|---|---|
| `avm-tf-lifecycle` | Module lifecycle (Proposed → Available → Orphaned → Deprecated), 0.x.y pre-GA versioning policy, ownership handover. |
| `avm-tf-classifications` | Resource vs Pattern vs Utility, when to use which, repo + module naming (`avm-res-`, `avm-ptn-`, `avm-utl-`). |
| `avm-tf-process` | Proposing a new module, repo bootstrap from the AVM TF template, `avm-module-owners-terraform` team, CODEOWNERS, branch protection, GitHub labels, PR approval logic, publishing to the Terraform Registry. |
| `avm-tf-azapi` | `azapi_resource` patterns (`type`/`body`/`retry`/`timeouts`/`locks`/`response_export_values`/per-RP `replace_triggers_refs`), the `TFFR3` AzureRM exception, ARM/Bicep → AzAPI translation, the `marketplace_partner_resource_id` TFNFR38 exception. |
| `avm-tf-migration` | The AzureRM → AzAPI migration playbook: the cardinality trap when extracting satellites into submodules, the canonical `moved {}` patterns for in-place and submodule moves, the end-to-end migration test recipe (0 destroys, then idempotent), `MoveResourceState` and `aztfmigrate` mechanics. |
| `avm-tf-interfaces` | Standard cross-cutting interfaces (`managed_identities`, `diagnostic_settings`, `role_assignments`, `private_endpoints`, `customer_managed_key`, `lock`, `tags`) — consumer-facing variable shapes and canonical implementations. |
| `avm-tf-submodules` | Designing submodules under `modules/<name>/` per TFRMNFR1: the parent-calls-once-with-internal-`for_each` rule, scalar vs map `resource_id` output shape, interface-lint variable-rename pattern, per-element `parent_id` derivation. |
| `avm-tf-codestyle` | File layout (`main.tf`, `variables.tf`, `outputs.tf`, `locals.tf`, `terraform.tf`, split `main.*.tf` files), provider pinning, `snake_case`, variable validation, `terrafmt`/`tflint`/`avmfix`. |
| `avm-tf-testing` | `examples/<name>/` (each is an applyable config), `tests/unit/` (provider-mocked), `tests/integration/` (real Azure), `./avm` script, OIDC federated identity for the `test` GitHub environment. |
| `avm-tf-telemetry` | The `main.telemetry.tf` pattern (`modtm_telemetry` + `random_uuid` + `azapi_client_config` + `modtm_module_source`), `enable_telemetry` variable, AzAPI telemetry headers. |
| `avm-tf-documentation` | `_header.md` / `_footer.md` (NEVER edit `README.md` directly — it is auto-generated), `make docs` / `./avm docs`, README structure for the Terraform Registry, example documentation conventions. |

## Install

### macOS / Linux

```bash
git clone https://github.com/lestermarch/azure-avm-terraform-copilot-skills.git
cd azure-avm-terraform-copilot-skills
./install.sh
```

### Windows (PowerShell)

```powershell
git clone https://github.com/lestermarch/azure-avm-terraform-copilot-skills.git
cd azure-avm-terraform-copilot-skills
.\install.ps1
```

Both scripts copy the skills to `~/.copilot/skills/` and the agent file to `~/.copilot/agents/`. You can also copy the files manually if you prefer.

## Use

### As an agent (recommended)

```bash
copilot --agent avm-tf
```

Standing context — AzAPI-first, AVM specs, 0.x.y versioning, standard interfaces, telemetry on by default — applies to every turn in the session.

### As skills only (no agent)

Just run `copilot` as normal. The skills are auto-discovered by their descriptions and will trigger on substantive AVM Terraform questions, for example:

- *"Migrate the search-searchservice AVM module to AzAPI per the current spec"* → `avm-tf-azapi` + `avm-tf-interfaces` + `avm-tf-codestyle`
- *"Propose a new AVM TF resource module for Azure DevCenter and scaffold the repo"* → `avm-tf-process` + `avm-tf-lifecycle` + `avm-tf-classifications`
- *"Wire up the standard `private_endpoints` and `diagnostic_settings` interfaces on this module"* → `avm-tf-interfaces`
- *"Why is my module failing the `terraform_unused_required_providers` lint check?"* → `avm-tf-codestyle`

## How the skills, the agent, and Microsoft's in-repo skill fit together

There are three layers:

1. **`.agents/skills/avm-terraform-module-development/`** — ships **inside every AVM TF repo** (and the template). Microsoft-maintained; focused on the local **dev loop** (`./avm pre-commit`, `./avm pr-check`, `./avm tf-test-unit`, `./avm test-examples`) and on the `azure-schema` CLI for ARM schema lookups. Always read this first when you're inside a module repo.
2. **These skills** — installed once at `~/.copilot/skills/`, available in **every** Copilot session anywhere on your machine. Focused on the **spec** — what AVM modules must look like, why AzAPI is mandatory, what the standard interfaces are, how to migrate existing modules. Useful both inside a module repo and when scaffolding a brand-new one.
3. **The `avm-tf` agent** — a persona overlay that sets standing AzAPI-first context for the whole session, locks fetches to authoritative sources, and nudges the model to consult the right skill rather than answer from memory.

This separation matters: when you're inside a module repo, both this skill set and Microsoft's in-repo skill are available, and they cover different concerns without duplicating each other.

## Evaluations

The skills are evaluated against a small but growing set of representative AVM Terraform questions, with each prompt run both with the skills loaded and as a vanilla baseline. The full prompts, assertions, per-run outputs, grading, and a side-by-side viewer live under [`evals/`](./evals/).

**Iteration-1 headline:** with-skill **23 / 23 (100%)** vs baseline **12 / 23 (52%)** — a **+46 percentage-point** lift. The biggest single corrections vs the baseline:

- The baseline recommends a **major version bump** for a breaking change (the AVM `SNFR12` 0.x.y pre-GA rule says minor).
- The baseline tells the user to **keep cross-cutting interface resources on `azurerm_*`** (current `TFFR3` says AzAPI for everything that has an AzAPI equivalent — `azurerm_management_lock`, `azurerm_role_assignment` etc. all do).
- The baseline never mentions [`aztfmigrate`](https://github.com/Azure/aztfmigrate) and uses the wrong `var.resource_types` key convention (`search_service` instead of TFFR6's `search_search_services`).
- The baseline gets the new module's repo name wrong (`terraform-azure-...` instead of `terraform-azurerm-...`).

See [`evals/README.md`](./evals/README.md) for the methodology, caveats (n=1 per config, hand-graded), and instructions for reproducing or extending the rubric.

## Authoritative sources

All skills and the agent point at:

- <https://azure.github.io/Azure-Verified-Modules/> (the AVM specs)
- <https://github.com/Azure/Azure-Verified-Modules> (the central AVM repo)
- <https://github.com/Azure/terraform-azurerm-avm-template> (the TF module template)
- <https://github.com/Azure/terraform-azurerm-avm-*> (every published AVM TF module)
- <https://registry.terraform.io/providers/Azure/azapi/latest> (AzAPI provider docs)
- <https://registry.terraform.io/providers/Azure/modtm/latest> (modtm telemetry provider)
- <https://learn.microsoft.com/azure/developer/terraform/> (Microsoft Learn Terraform on Azure)

The agent reminds the model to check the AVM specs' `Last Modified (UTC)` column and to fetch the source rather than rely on memory — AVM is evolving fast (the AzAPI mandate itself is a 2026 change).

## License

[MIT](LICENSE) — matches AVM's own licensing requirement ([SNFR10](https://azure.github.io/Azure-Verified-Modules/spec/SNFR10)).

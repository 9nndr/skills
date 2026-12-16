# Proposing a new AVM Terraform resource module for Azure DevCenter

Target ARM resource: `Microsoft.DevCenter/devcenters`.

Because this deploys one primary Azure resource, classify it as a **Resource module** (`avm-res-*`). Under `RMFR1`, the module should create a single DevCenter instance, plus supported standard AVM interfaces. It must not be a thin wrapper over `azapi_resource`; `RMFR2` expects value-add such as consistent interfaces, validation, examples, tests, documentation, telemetry, and WAF-aligned defaults.

## 1. Proposal issue: where to open it and what to put in it

Open a **module proposal issue** in `Azure/Azure-Verified-Modules` using:

- <https://aka.ms/AVM/ModuleProposal>

The proposal starts the module in the **Proposed** lifecycle state. Per the loaded lifecycle/process guidance, include at least:

1. **Module name**: `avm-res-devcenter-devcenter`
2. **Language**: Terraform
3. **Module class**: Resource module
4. **Primary Azure resource**: `Microsoft.DevCenter/devcenters`
5. **Description**: for example:
   > Azure Verified Module resource module for deploying a single Azure DevCenter (`Microsoft.DevCenter/devcenters`) with supported AVM standard interfaces such as tags, locks, diagnostic settings, role assignments, managed identities, private endpoints and customer-managed key if supported by the service/API.
6. **Proposed module owner(s)**: your Microsoft GitHub handle and Microsoft identity. Because you are a Microsoft FTE, you are eligible to own the module. `SNFR8` requires module owners to be Microsoft FTEs today.
7. **Rationale / value-add**: explain why this is not just a raw `azapi_resource` wrapper:
   - consistent AVM interface variables (`RMFR4`, `RMFR5`)
   - AzAPI-first implementation (`TFFR3`)
   - consumer-configurable `resource_types`, `retry`, and `timeouts` (`TFFR6`, `TFFR7`)
   - examples and tests
   - generated documentation and telemetry
8. **Initial support plan**: state that you will maintain the module, triage issues, and support only the latest release as expected by `SNFR12`.

After triage, the AVM core team moves labels through the normal flow, such as `Status: Owners Identified 🤘`, `Status: Ready For Repository Creation 📝`, and `Status: Repository Created 📄`.

Do **not** create the Azure org repo yourself. Wait for AVM core to approve the proposal and create it from the Terraform AVM template.

## 2. Naming conventions

For `Microsoft.DevCenter/devcenters`:

| Item | Value |
|---|---|
| Module class | Resource module |
| AVM module name | `avm-res-devcenter-devcenter` |
| GitHub repo name | `Azure/terraform-azurerm-avm-res-devcenter-devcenter` |
| Terraform Registry source | `Azure/avm-res-devcenter-devcenter/azurerm` |
| Primary Terraform resource symbol | `azapi_resource.this` |
| TFFR6 `resource_types` key | `devcenter_devcenters` |
| ARM type value | `Microsoft.DevCenter/devcenters@<api-version>` |

Relevant rules:

- `RMNFR1`: resource modules use `avm-res-<resource-provider>-<ARM-resource-type>`.
- `RMFR1`: deploy one primary resource instance.
- `RMFR2`: no low-value wrapper modules.
- `TFRMNFR2`: the primary resource must be named `this`, for example `azapi_resource.this`.
- `TFNFR4`: Terraform identifiers use lower `snake_case`.
- The repo still starts with `terraform-azurerm-` and the Registry source still ends with `/azurerm`; that is the Terraform Registry naming convention, not permission to use AzureRM for implementation.

## 3. How to get write access after the repo is created

Terraform AVM repo access is managed through the single GitHub team:

- `@Azure/avm-module-owners-terraform`

As a Microsoft FTE, request the **`Azure Verified Module Owners Terraform`** entitlement in **Core Identity**. Do not ask for direct individual repo permissions; AVM guidance treats that as a pitfall. Once the entitlement is approved and syncs to GitHub, you get the appropriate access through the team.

Also ensure the repo has the required admin teams per `SNFR9`:

- `@Azure/avm-core-team-technical-terraform`
- `@Azure/terraform-avm`

Configure `.github/CODEOWNERS` for the module owner(s), for example:

```text
*       @your-microsoft-github-handle @second-owner-if-any
```

Branch protection must satisfy `TFNFR3`: PRs required, CODEOWNERS review required, stale approvals dismissed, most recent reviewable push approved, linear history, no force pushes, no deletions, and no admin bypass.

## 4. What the bootstrapped repo contains

The AVM core team creates the repo from `Azure/terraform-azurerm-avm-template`. Expect the standard AVM Terraform layout:

```text
terraform-azurerm-avm-res-devcenter-devcenter/
├── terraform.tf
├── main.tf
├── main.telemetry.tf
├── variables.tf
├── outputs.tf
├── locals.tf
├── _header.md
├── _footer.md
├── README.md
├── LICENSE
├── Makefile
├── avm / avm.ps1 / avm.bat
├── .terraform-docs.yml
├── examples/
│   ├── .terraform-docs.yml
│   └── default/
│       ├── main.tf
│       ├── variables.tf
│       ├── _header.md
│       ├── _footer.md
│       └── README.md
├── tests/
│   ├── unit/
│   └── integration/
├── modules/
├── .github/
│   ├── workflows/
│   ├── CODEOWNERS
│   ├── issue templates
│   └── policies/branchprotection.yml
└── .agents/skills/avm-terraform-module-development/
```

Important files and rules:

- `main.tf`: replace placeholder implementation with `azapi_resource.this`.
- `terraform.tf`: provider constraints only. Keep `azapi`, `modtm`, and usually `random`; include `azurerm` only if a documented `TFFR3` exception is genuinely required.
- `main.telemetry.tf`: template-managed `modtm` telemetry. Do not edit unless `local.main_location` genuinely needs adjustment. `SFR3`/`SFR4` require telemetry on by default with `enable_telemetry = true` and consumer opt-out.
- `_header.md` and `_footer.md`: edit these, not `README.md`. `README.md` is generated by `terraform-docs` (`TFNFR23`). `_footer.md` must keep the Data Collection notice (`SFR3`).
- `LICENSE`: MIT (`SNFR10`).
- `.github` workflows and policy files: used for CI, PR checks, labels, and branch protection.
- `.agents/skills/avm-terraform-module-development/`: in-repo canonical development-loop guidance.

The template TODOs also include setting up the GitHub `test` environment, OIDC federated identity, and resolving all `TODO` comments.

## 5. The first commit you should make

Make the first contributor commit a focused initialization commit that turns the template into a DevCenter module identity and minimal implementation. Suggested commit title:

```text
feat: initialize DevCenter resource module
```

Edit these first:

1. `.github/CODEOWNERS`
   - Add the Microsoft FTE owner handle(s).

2. `_header.md`
   - Change the title to `terraform-azurerm-avm-res-devcenter-devcenter`.
   - Add a short DevCenter description.
   - Add a features list.
   - Add a minimal quick-start using:

   ```hcl
   module "devcenter" {
     source  = "Azure/avm-res-devcenter-devcenter/azurerm"
     version = "~> 0.1"

     name                = "dc-example"
     location            = "westeurope"
     resource_group_name = "rg-example"
   }
   ```

3. `terraform.tf`
   - Keep provider pinning in the AVM style:
     - `required_version = ">= 1.9, < 2.0"`
     - `Azure/azapi` pinned with `~>`
     - `Azure/modtm` pinned with `~>`
     - `hashicorp/random` if the template/examples use it
   - Do not include `azurerm` unless you have a real `TFFR3` exception.

4. `variables.tf`
   - Add required inputs:
     - `name` — no default (`RMNFR2` / `SNFR25`: primary resource name must not be defaulted)
     - `location`
     - `resource_group_name`
   - Add resource-specific DevCenter inputs with validations where values are finite (`TFNFR7`, `TFNFR8`).
   - Add `resource_types` with key `devcenter_devcenters` (`TFFR6`).
   - Add `retry` and `timeouts` (`TFFR7`).
   - Add supported standard interfaces using exact names from `RMFR4`/`RMFR5`:
     - `tags`
     - `lock`
     - `role_assignments`
     - `diagnostic_settings`
     - `managed_identities` if DevCenter supports managed identity in the selected API
     - `private_endpoints` if DevCenter supports private endpoint connections / private link
     - `customer_managed_key` only if the DevCenter API supports CMK
     - `alerts` is SHOULD if useful/supported
   - Keep `enable_telemetry` last and default it to `true` (`SFR4`).

5. `locals.tf`
   - Add reusable locals such as managed identity type and role-definition ID/name helpers.

6. `main.tf`
   - Implement the primary resource with AzAPI:

   ```hcl
   data "azapi_client_config" "current" {}

   resource "azapi_resource" "this" {
     type      = var.resource_types.devcenter_devcenters
     parent_id = "/subscriptions/${data.azapi_client_config.current.subscription_id}/resourceGroups/${var.resource_group_name}"
     name      = var.name
     location  = var.location
     tags      = var.tags

     body = {
       properties = {
         # Map DevCenter ARM properties here.
       }
     }

     response_export_values = []
     replace_triggers_refs  = []
   }
   ```

   Then add dynamic `retry` and `timeouts` blocks driven by `var.retry` and `var.timeouts`. Do not hard-code the type string inline (`TFFR6`). Do not omit `response_export_values` (`TFFR4`) or `replace_triggers_refs` (`TFFR5`).

7. `main.<interface>.tf` files as needed
   - For non-trivial interfaces, split implementation into files such as:
     - `main.private_endpoint.tf`
     - `main.customer_managed_key.tf`
   - New modules should implement cross-cutting interface resources with AzAPI where equivalents exist, per `TFFR3` guidance.

8. `outputs.tf`
   - Add discrete outputs only, for example:
     - `name`
     - `resource_id`
     - useful computed properties from `azapi_resource.this.output.*`
   - Do not output the entire resource object (`TFFR2`).

9. `examples/default/`
   - Make the minimal real example call `source = "../.."`.
   - Create only example dependencies that the module must not create internally, such as the test resource group.

10. `tests/unit/`
   - Add provider-mocked tests for validation/default logic.
   - Use `command = apply` with mocked providers as expected by AVM testing guidance.

11. `README.md`
   - Do **not** edit by hand. Regenerate it via `./avm docs` / `./avm pre-commit` and commit the generated diff.

If the service needs child resources with independent lifecycle, put them under `modules/<child-name>/` per `TFRMNFR1`, unless they deserve their own published AVM module.

## 6. Local development loop before opening the first PR

Do not run Terraform until the repo exists and you are working locally. For the eventual local loop, use the AVM script, not ad hoc one-off commands.

On Windows, use `.vm.ps1`; on Linux/macOS use `./avm`. In non-interactive shells, set `PORCH_NO_TUI=1`.

Minimum before PR:

```powershell
$env:PORCH_NO_TUI = "1"
.\avm.ps1 pre-commit
.\avm.ps1 tf-test-unit
.\avm.ps1 pr-check
```

What these cover:

- `pre-commit`: `terraform fmt`, `tflint`, `avmfix`, `terraform-docs`, file-layout checks, validation.
- `tf-test-unit`: Terraform native tests in `tests/unit/` with mocked providers.
- `pr-check`: same class of checks CI will run, including generated documentation drift.

For real Azure validation when ready:

```powershell
$env:PORCH_NO_TUI = "1"
.\avm.ps1 tf-test-integration
$env:AVM_EXAMPLE = "default"
.\avm.ps1 test-examples
```

Integration/example testing requires the repo's `test` GitHub environment and OIDC setup:

1. Create GitHub environment `test`.
2. Add environment protection / approval.
3. Create a user-assigned managed identity in the test subscription.
4. Grant least privilege, commonly `Contributor`; add `User Access Administrator` only if testing role assignments requires it.
5. Add a federated credential with subject:

   ```text
   repo:Azure/terraform-azurerm-avm-res-devcenter-devcenter:environment:test
   ```

6. Store environment secrets expected by the template workflows:
   - `ARM_CLIENT_ID`
   - `ARM_SUBSCRIPTION_ID`
   - `ARM_TENANT_ID`

AVM guidance forbids service principal secrets for CI; use OIDC federated identity.

Also apply standard labels with the AVM label script once you have admin rights (`SNFR23`), and ensure branch protection is active (`TFNFR3`).

## 7. First release version

The first release should be:

```text
v0.1.0
```

The Terraform Registry module version is `0.1.0`.

Do not use `1.0.0`. `SNFR12` and the AVM lifecycle guidance require all AVM modules to stay in `0.x.y` while the AVM framework is pre-GA. Practical versioning:

- first release: `0.1.0`
- non-breaking fixes: `0.1.1`, `0.1.2`, ...
- breaking changes while pre-GA: `0.2.0`, `0.3.0`, ...

After the first PR merges, the template release automation should tag `v0.1.0` and publish to the Terraform Registry as:

```hcl
module "devcenter" {
  source  = "Azure/avm-res-devcenter-devcenter/azurerm"
  version = "~> 0.1"
}
```

## Checklist from zero to first PR

1. Open proposal issue via `aka.ms/AVM/ModuleProposal`.
2. Use name `avm-res-devcenter-devcenter` and class `Resource`.
3. List yourself as Microsoft FTE owner.
4. Wait for AVM approval and repo creation from the template.
5. Request Core Identity entitlement `Azure Verified Module Owners Terraform`.
6. Confirm repo admin teams from `SNFR9`.
7. Configure CODEOWNERS and branch protection (`TFNFR3`).
8. Replace template TODOs with AzAPI-first DevCenter implementation.
9. Use exact AVM interface variable names where supported (`RMFR4`, `RMFR5`).
10. Keep telemetry on by default (`SFR3`, `SFR4`).
11. Edit `_header.md` / `_footer.md`, never `README.md` directly (`TFNFR23`).
12. Add default example and unit tests; add integration/examples for supported interfaces.
13. Run `pre-commit`, `tf-test-unit`, and `pr-check`; run integration/example tests when OIDC test environment is ready.
14. Open the first PR.
15. First release: `v0.1.0`, not `v1.0.0` (`SNFR12`).

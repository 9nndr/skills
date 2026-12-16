# Proposing a new AVM Terraform resource module: Azure DevCenter

> Scope: this is the process for a *new* AVM Terraform resource module for `Microsoft.DevCenter/devcenters`. First, check the AVM module indexes and Terraform Registry. If a DevCenter module already exists, do not open a duplicate proposal; contribute issues/PRs to the existing repo instead.

## 1. Proposal issue: where to open it and what to put in it

Open a **new module proposal** issue in the central Azure Verified Modules repository, `Azure/Azure-Verified-Modules`, using the module proposal issue template.

Fill it in like this:

```md
### Check for previous/existing GitHub issues/module proposals
- [x] I have checked for previous/existing GitHub issues/module proposals.

### Check this module doesn't already exist in the module indexes
- [x] I have checked that this module doesn't already exist in the module indexes.

### Bicep or Terraform?
Terraform

### Module Classification?
Resource Module

### Module Name
avm-res-devcenter-devcenter

### Module Details
AVM Terraform resource module for Azure DevCenter dev centers:
Microsoft.DevCenter/devcenters.

Initial scope:
- Create and manage the DevCenter resource itself.
- Use AzAPI as the primary provider.
- Support standard AVM interfaces where applicable, such as tags, managed identity, diagnostic settings, locks, role assignments, and private endpoints only if supported/appropriate for the resource.
- Implement ARM child resources as Terraform submodules if they are included, for example catalogs, projects, environment types, galleries, or attached networks, depending on the RP model and agreed scope.

### Do you want to be the owner of this module?
Yes

### Module Owner's GitHub Username (handle)
<your-github-handle>

### (Optional) Secondary Module Owner's GitHub Username (handle)
<secondary-owner-handle, strongly recommended if available>
```

Because you are a Microsoft FTE, you can be the required Microsoft-owned module owner. External contributors may contribute, but Terraform AVM ownership/access is currently handled through Microsoft-controlled GitHub teams.

## 2. Naming conventions

For `Microsoft.DevCenter/devcenters`:

| Item | Value |
|---|---|
| ARM resource type | `Microsoft.DevCenter/devcenters` |
| AVM Terraform module name | `avm-res-devcenter-devcenter` |
| GitHub repository name | `terraform-azure-avm-res-devcenter-devcenter` |
| Terraform Registry source | `Azure/avm-res-devcenter-devcenter/azure` |
| Example source block | `source = "Azure/avm-res-devcenter-devcenter/azure"` |

Why:

- Terraform AVM resource modules use `avm-res-<resource provider>-<ARM resource type>`.
- Drop `Microsoft.` from the provider namespace: `Microsoft.DevCenter` -> `devcenter`.
- Use the singular ARM resource type name: `devcenters` -> `devcenter`.
- Current AVM Terraform repository naming uses `terraform-azure-...` because the Terraform Registry requires the provider segment in the repository name, and AVM’s current provider segment is `azure`.
- Older modules may still show `terraform-azurerm-...` and `/azurerm` registry sources; for a brand-new module, follow the approved name from the proposal/index and current AVM guidance.

## 3. Getting write access after the repo is created

After the proposal is approved, the AVM/Terraform maintainers create and bootstrap the repository in the `Azure` GitHub organization.

For Terraform modules, do **not** ask for direct user permissions on the repo. AVM requires access through GitHub teams.

As a Microsoft FTE:

1. Request the internal entitlement named **Azure Verified Module Owners Terraform** in Core Identity.
2. That entitlement adds you to the Azure GitHub team `avm-module-owners-terraform`.
3. Once the repo is created/configured, that team grants module-owner write access.
4. The AVM core Terraform team and Terraform PG team retain required admin access, typically through:
   - `@Azure/avm-core-team-technical-terraform`
   - `@Azure/terraform-avm`

If you need temporary admin-level repo settings work, follow the internal Azure OSS/repo access process, but normal module development should happen through the Terraform module-owner team.

## 4. What the bootstrapped repo contains

The new repo is normally generated from the AVM Terraform template. Exact contents evolve, but expect roughly:

```text
.github/workflows/
  pr-check.yml
  test-examples-template.yml
.devcontainer/
.vscode/
.editorconfig
.gitattributes
.gitignore
.terraform-docs.yml
AGENTS.md
CODE_OF_CONDUCT.md
CONTRIBUTING.md
LICENSE
Makefile
README.md
SECURITY.md
SUPPORT.md
_header.md
_footer.md
avm
avm.bat
avm.ps1
examples/
modules/
tests/
locals.tf
main.tf
main.privateendpoint.tf
main.telemetry.tf
outputs.tf
terraform.tf
variables.tf
```

Important template features:

- MIT license and Microsoft OSS boilerplate.
- AVM documentation generation through `_header.md`, `_footer.md`, `.terraform-docs.yml`, and generated `README.md`.
- AVM wrapper scripts: `avm`, `avm.ps1`, `avm.bat`.
- A `Makefile` that delegates to central AVM Terraform governance targets.
- PR validation workflow and example-test workflow.
- Placeholder Terraform implementation, often with `TODO` markers and sample resources that must be replaced.
- Standard AVM variables/interfaces such as telemetry, tags, locks, role assignments, private endpoints, managed identity, and diagnostics depending on the template version.

## 5. The first commit to make

Make the first commit a focused “convert template to DevCenter skeleton” commit. Do not try to implement every child resource in the first commit.

Suggested commit message:

```text
feat: initialize DevCenter resource module
```

Edit these first:

1. **`_header.md`**
   - Replace the template text with a short description of the DevCenter module.

2. **`terraform.tf`**
   - Ensure provider requirements match current AVM Terraform requirements.
   - New AVM resource modules should use `Azure/azapi` for ARM resources.
   - Use AzureRM only for a documented exception where AzAPI has no equivalent.

3. **`main.tf`**
   - Remove the template placeholder resource.
   - Add the primary DevCenter resource as `azapi_resource.this`.
   - Source the type from `var.resource_types.devcenter_devcenters`, not a hard-coded string.
   - Keep the initial body small and correct.

4. **`variables.tf`**
   - Define the minimum required inputs, typically `name`, `location`, and the resource group parent identifier/name pattern agreed for the module.
   - Add `resource_types` with a default like:

     ```hcl
     variable "resource_types" {
       type = object({
         devcenter_devcenters = optional(string, "Microsoft.DevCenter/devcenters@<stable-api-version>")
       })
       default  = {}
       nullable = false
     }
     ```

   - Keep standard AVM inputs that apply: `tags`, `enable_telemetry`, `lock`, `role_assignments`, etc.
   - Remove template-only variables that do not apply.

5. **`outputs.tf`**
   - Export at least the primary resource ID, for example `resource_id = azapi_resource.this.id`.
   - Add other outputs only if they are stable and useful.

6. **`examples/default` or `examples/basic`**
   - Add the simplest working usage of the module.
   - Include only the dependencies needed to create a DevCenter, commonly a resource group plus the module call.

7. **`tests/unit` and/or `tests/integration`**
   - Add or adapt minimal tests so CI can validate the example/module shape.

8. **`README.md`**
   - Do not hand-edit generated sections. Update `_header.md`, `_footer.md`, and Terraform descriptions, then regenerate docs.

If you add child resources in the first PR, implement each ARM child resource as a submodule under `modules/<singular-child-name>/`, with its own `main.tf`, `variables.tf`, `outputs.tf`, `terraform.tf`, `_header.md`, and `_footer.md`. However, for the first PR, it is usually easier to get the root DevCenter resource merged first.

## 6. Local development and validation loop before opening the PR

From the repo root, on Windows, use the AVM wrapper:

```powershell
# format, generate docs, sync governed files
.\avm.ps1 pre-commit

# run the same style checks used by PR validation
.\avm.ps1 pr-check

# run Terraform unit tests if present
.\avm.ps1 tf-test-unit

# run example tests when ready and authenticated to Azure
.\avm.ps1 test-examples
```

Useful loop:

1. Edit Terraform and examples.
2. Run `.\avm.ps1 pre-commit` after meaningful changes so docs and generated files are current.
3. Run `.\avm.ps1 pr-check` before every push.
4. Run unit tests.
5. Run example/integration tests only when you have an Azure subscription/test environment and the example is expected to deploy and destroy cleanly.
6. Review `git diff` for generated README changes, TODO markers, hard-coded API types, provider mistakes, and accidental secrets.
7. Push a branch and open a PR against the new module repo.

For Linux/macOS the equivalent wrapper is usually:

```bash
./avm pre-commit
./avm pr-check
./avm tf-test-unit
./avm test-examples
```

## 7. First release version

Use **`v0.1.0`** for the first release tag, resulting in Terraform Registry version **`0.1.0`**.

Do not start at `v1.0.0`. AVM Terraform resource modules commonly begin at `0.1.0` for the initial public release, then follow semantic versioning from there. The release should be cut only after the initial implementation PR is merged, required checks pass, documentation is generated, and the module is ready for Registry publication.

## End-to-end checklist

```md
- [ ] Check AVM indexes and Registry for an existing DevCenter module.
- [ ] Open module proposal issue in Azure/Azure-Verified-Modules.
- [ ] Use module name `avm-res-devcenter-devcenter` unless AVM maintainers prescribe a different approved name.
- [ ] Volunteer as owner and include your GitHub handle.
- [ ] Wait for approval and repo creation.
- [ ] Request `Azure Verified Module Owners Terraform` entitlement in Core Identity.
- [ ] Create a branch in `Azure/terraform-azure-avm-res-devcenter-devcenter`.
- [ ] Replace template TODO implementation with `azapi_resource.this` for `Microsoft.DevCenter/devcenters`.
- [ ] Add minimal variables, outputs, docs header/footer, examples, and tests.
- [ ] Run `.\avm.ps1 pre-commit`.
- [ ] Run `.\avm.ps1 pr-check`.
- [ ] Run unit/example tests as appropriate.
- [ ] Open the first PR.
- [ ] After merge, cut first release as `v0.1.0` / Registry `0.1.0`.
```

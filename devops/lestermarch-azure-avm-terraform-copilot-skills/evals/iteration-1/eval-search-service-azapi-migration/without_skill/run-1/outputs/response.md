# Migrating `terraform-azurerm-avm-res-search-searchservice` primary resource to AzAPI

Below is the pattern I would use for the AVM migration: make the Azure AI Search service itself an `azapi_resource`, keep the AVM standard interface resources on their existing specialized providers, and publish an explicit state-migration upgrade note.

## 1. Replace `azurerm_search_service.this` with `azapi_resource.this`

This assumes the module already has variables such as `name`, `location`, `resource_group_name`, `sku`, `replica_count`, `partition_count`, `hosting_mode`, `local_authentication_enabled`, `public_network_access_enabled`, `semantic_search_sku`, `tags`, and any existing network/CMK/identity locals. Adjust only the right-hand-side variable names if the module uses slightly different names.

```hcl
locals {
  # Keep the parent as the resource group ARM ID. If the module already has a
  # resource group data source/local ID, use that instead.
  resource_group_id = "/subscriptions/${data.azurerm_client_config.current.subscription_id}/resourceGroups/${var.resource_group_name}"

  # Search ARM uses disableLocalAuth; azurerm_search_service exposed the inverse.
  disable_local_auth = var.local_authentication_enabled == null ? null : !var.local_authentication_enabled

  # Azure AI Search ARM uses string values for public network access.
  public_network_access = var.public_network_access_enabled == null ? null : (
    var.public_network_access_enabled ? "enabled" : "disabled"
  )

  # Example shape. If the module already has a local for network rules, keep it
  # and project it to the ARM schema below.
  network_rule_set = var.network_rule_set == null ? null : {
    bypass = try(var.network_rule_set.bypass, null)
    ipRules = [
      for ip in try(var.network_rule_set.ip_rules, []) : {
        value = ip
      }
    ]
  }

  # Example CMK mapping. Use the module's existing CMK variable/local if present.
  encryption_with_cmk = var.encryption_with_cmk == null ? null : {
    enforcement = var.encryption_with_cmk.enforcement
  }
}

resource "azapi_resource" "this" {
  type      = var.resource_types.search_service
  name      = var.name
  parent_id = local.resource_group_id
  location  = var.location
  tags      = var.tags

  # AzAPI v2 expects an HCL object, not jsonencode(...).
  body = {
    sku = {
      name = var.sku
    }

    properties = {
      authOptions                     = var.auth_options
      disableLocalAuth                = local.disable_local_auth
      disabledDataExfiltrationOptions = var.disabled_data_exfiltration_options
      encryptionWithCmk               = local.encryption_with_cmk
      hostingMode                     = var.hosting_mode
      networkRuleSet                  = local.network_rule_set
      partitionCount                  = var.partition_count
      publicNetworkAccess             = local.public_network_access
      replicaCount                    = var.replica_count
      semanticSearch                  = var.semantic_search_sku
    }
  }

  # Prevent null optional properties being sent to ARM and reduce noisy drift when
  # an optional input is omitted.
  ignore_null_property = true

  # Export the values normally needed by outputs and dependent resources.
  response_export_values = [
    "properties.endpoint",
    "properties.privateEndpointConnections",
    "properties.provisioningState"
  ]

  # These paths are examples of Search service values that are effectively
  # create-time choices in practice. Keep this list intentionally small and only
  # include paths for which replacement is truly required by the service/API.
  replace_triggers_refs = [
    "body.sku.name",
    "body.properties.hostingMode"
  ]

  dynamic "retry" {
    for_each = var.retry == null || length(var.retry.error_message_regex) == 0 ? [] : [var.retry]

    content {
      error_message_regex  = retry.value.error_message_regex
      interval_seconds     = retry.value.interval_seconds
      max_interval_seconds = retry.value.max_interval_seconds
      multiplier           = retry.value.multiplier
      randomization_factor = retry.value.randomization_factor
    }
  }

  timeouts {
    create = var.timeouts.create
    read   = var.timeouts.read
    update = var.timeouts.update
    delete = var.timeouts.delete
  }

  lifecycle {
    precondition {
      condition     = can(regex("^Microsoft\\.Search/searchServices@[0-9]{4}-[0-9]{2}-[0-9]{2}(-preview)?$", var.resource_types.search_service))
      error_message = "resource_types.search_service must be a Microsoft.Search/searchServices API version, for example Microsoft.Search/searchServices@2025-05-01."
    }
  }
}
```

If the module supports managed identity, put the same identity shape on `azapi_resource.this` instead of leaving it in `body`:

```hcl
dynamic "identity" {
  for_each = local.managed_identities.system_assigned || length(local.managed_identities.user_assigned_resource_ids) > 0 ? [local.managed_identities] : []

  content {
    type = identity.value.system_assigned && length(identity.value.user_assigned_resource_ids) > 0 ? "SystemAssigned, UserAssigned" : (
      identity.value.system_assigned ? "SystemAssigned" : "UserAssigned"
    )
    identity_ids = identity.value.user_assigned_resource_ids
  }
}
```

Update outputs and dependencies from `azurerm_search_service.this.*` to `azapi_resource.this.*`. For example:

```hcl
output "resource_id" {
  value = azapi_resource.this.id
}

output "name" {
  value = azapi_resource.this.name
}

output "endpoint" {
  value = try(azapi_resource.this.output.properties.endpoint, null)
}

output "resource" {
  value = azapi_resource.this
}
```

## 2. Required module-level variables

Add these variables at module level. The `azapi_resource` consumes all three directly: `type = var.resource_types.search_service`, the dynamic `retry` block reads `var.retry`, and the `timeouts` block reads `var.timeouts`.

```hcl
variable "resource_types" {
  type = object({
    search_service = optional(string, "Microsoft.Search/searchServices@2025-05-01")
  })
  default     = {}
  nullable    = false
  description = <<DESCRIPTION
A map of Azure resource type API versions used by this module's AzAPI resources.
Override only when you need to pin or test a different API version.
DESCRIPTION

  validation {
    condition     = can(regex("^Microsoft\\.Search/searchServices@[0-9]{4}-[0-9]{2}-[0-9]{2}(-preview)?$", var.resource_types.search_service))
    error_message = "resource_types.search_service must be in the form Microsoft.Search/searchServices@yyyy-mm-dd or Microsoft.Search/searchServices@yyyy-mm-dd-preview."
  }
}

variable "retry" {
  type = object({
    error_message_regex  = optional(list(string), [])
    interval_seconds     = optional(number, null)
    max_interval_seconds = optional(number, null)
    multiplier           = optional(number, null)
    randomization_factor = optional(number, null)
  })
  default     = null
  nullable    = true
  description = <<DESCRIPTION
Retry configuration for AzAPI operations. When null, no explicit AzAPI retry block is emitted.
Set error_message_regex to one or more Go regular expressions that should trigger a retry.
DESCRIPTION
}

variable "timeouts" {
  type = object({
    create = optional(string, "30m")
    read   = optional(string, "5m")
    update = optional(string, "30m")
    delete = optional(string, "30m")
  })
  default     = {}
  nullable    = false
  description = "Timeouts for creating, reading, updating, and deleting the Search service AzAPI resource."
}
```

A consumer override would look like this:

```hcl
module "search" {
  source = "Azure/avm-res-search-searchservice/azurerm"

  # ...existing inputs...

  resource_types = {
    search_service = "Microsoft.Search/searchServices@2025-05-01"
  }

  retry = {
    error_message_regex  = ["(?i)timeout", "(?i)temporarily unavailable", "(?i)too many requests"]
    interval_seconds     = 10
    max_interval_seconds = 120
  }

  timeouts = {
    create = "60m"
    read   = "5m"
    update = "60m"
    delete = "60m"
  }
}
```

## 3. Clean Terraform state migration

Do not let Terraform plan this as `destroy azurerm_search_service.this` plus `create azapi_resource.this`. The Azure resource ID is identical, but the Terraform state schema and provider type are different.

Recommended upgrade notes for existing consumers:

1. Upgrade the module code, but do not apply yet.
2. Back up state.
3. Remove the old AzureRM resource address from Terraform state only.
4. Import the same remote Azure AI Search service into the new AzAPI address.
5. Run `terraform plan` and confirm there is no replacement.

CLI example for a root module consuming this AVM module:

```bash
terraform state pull > terraform.tfstate.backup
terraform state rm 'module.search.azurerm_search_service.this'
terraform import 'module.search.azapi_resource.this' '/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Search/searchServices/search-example?api-version=2025-05-01'
terraform plan
```

With Terraform 1.5+ you can also document an import block, but users still need to ensure the old AzureRM address is removed from state or represented by a `removed` block with `destroy = false`:

```hcl
removed {
  from = module.search.azurerm_search_service.this

  lifecycle {
    destroy = false
  }
}

import {
  to = module.search.azapi_resource.this
  id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Search/searchServices/search-example?api-version=2025-05-01"
}
```

Caveats:

- A `moved` block is not the right tool here. It is safe for address moves where Terraform can preserve compatible state, but it cannot reliably transform an `azurerm_search_service` state object into an `azapi_resource` state object.
- `terraform state mv` has the same caveat: it changes addresses, not provider schemas. Do not use it for this provider/type conversion.
- AzAPI import IDs should include the ARM resource ID and, preferably, `?api-version=2025-05-01` so the imported resource is read with the same API version as the module.
- After import, small diffs usually mean the AzAPI `body` does not exactly match what the ARM API returns or what the previous AzureRM resource created. Fix the `body` mapping or use `ignore_null_property`; do not apply a replacement unless you intentionally changed an immutable service property.

## 4. Version bump

This warrants a **major version bump**.

Even if the remote Azure AI Search service does not need to be recreated, the module changes its primary Terraform resource type and requires an explicit state migration. It also introduces/raises the required AzAPI provider dependency. That is a breaking upgrade experience under semantic versioning.

## 5. Standard interface resources: keep them on `azurerm_*`

Do not mechanically migrate the AVM standard interfaces just because the primary resource moved to AzAPI.

Keep these on the established AzureRM resources unless there is a specific API gap:

```hcl
resource "azurerm_management_lock" "this" {
  # lock interface
}

resource "azurerm_role_assignment" "this" {
  # role_assignments interface
}

resource "azurerm_monitor_diagnostic_setting" "this" {
  # diagnostic_settings interface
}

resource "azurerm_private_endpoint" "this" {
  # private_endpoints interface
}
```

Reasoning:

- The AzAPI-primary requirement is about the module's primary Azure resource and AzAPI-first coverage of service-specific resource types.
- Locks, role assignments, diagnostic settings, and private endpoints are cross-cutting Azure platform resources, not the Search service primary resource.
- The AzureRM provider has mature, strongly typed implementations for these standard interfaces and is what most AVM modules use for consistent behavior.
- Moving them to AzAPI would add risk and reduce usability without improving compliance, unless a particular interface has an AzureRM feature gap.

So the migration target is: `azapi_resource.this` for `Microsoft.Search/searchServices`, while the standard interfaces remain on their current `azurerm_*` resources.

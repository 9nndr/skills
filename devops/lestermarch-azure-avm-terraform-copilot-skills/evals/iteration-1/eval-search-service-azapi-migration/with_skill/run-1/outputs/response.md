# AVM Search Service: migrate the primary resource from AzureRM to AzAPI

The loaded AVM Terraform skills route this question to `avm-tf-azapi`, `avm-tf-interfaces`, `avm-tf-codestyle`, and `avm-tf-lifecycle`. Treating those as authoritative:

- `TFFR3` makes AzAPI the default provider for AVM Terraform resources. AzureRM is allowed only for a narrow, documented no-AzAPI-equivalent exception.
- `TFFR4` requires `response_export_values` on AzAPI resources, even when empty.
- `TFFR5` requires `replace_triggers_refs` on AzAPI resources, even when empty.
- `TFFR6` requires AzAPI `type` strings to come from a module-level `resource_types` variable, not inline literals.
- `TFFR7` requires module-level `retry` and `timeouts` variables and requires every AzAPI resource to consume them.
- `TFRMNFR2` keeps the primary resource's Terraform name as `this`.
- `RMFR4`/`RMFR5` keep the standard interface variable names and shapes consistent across modules.
- `SNFR12` keeps AVM Terraform releases in `0.x.y` until AVM GA guidance changes.

## 1. Replace `azurerm_search_service.this` with `azapi_resource.this`

Below is a pasteable primary-resource pattern for `main.tf`. It assumes the module already has the usual resource-specific variables (`name`, `location`, `resource_group_name`, `sku`, `replica_count`, `partition_count`, `hosting_mode`, `public_network_access_enabled`, etc.) and the standard AVM interface variables (`tags`, `managed_identities`, `customer_managed_key`). Adjust only variable names that differ in the current repository.

```hcl
data "azapi_client_config" "current" {}

locals {
  identity_type = (
    var.managed_identities.system_assigned && length(var.managed_identities.user_assigned_resource_ids) > 0 ? "SystemAssigned, UserAssigned" :
    var.managed_identities.system_assigned ? "SystemAssigned" :
    length(var.managed_identities.user_assigned_resource_ids) > 0 ? "UserAssigned" :
    null
  )

  search_service_parent_id = "/subscriptions/${data.azapi_client_config.current.subscription_id}/resourceGroups/${var.resource_group_name}"

  search_service_properties = merge(
    {
      hostingMode         = var.hosting_mode
      partitionCount      = var.partition_count
      publicNetworkAccess = var.public_network_access_enabled ? "enabled" : "disabled"
      replicaCount        = var.replica_count
    },
    var.local_authentication_enabled == null ? {} : {
      disableLocalAuth = !var.local_authentication_enabled
    },
    var.local_authentication_enabled == true && var.authentication_failure_mode != null ? {
      authOptions = {
        aadOrApiKey = {
          aadAuthFailureMode = var.authentication_failure_mode
        }
      }
    } : {},
    var.allowed_ips == null || length(var.allowed_ips) == 0 ? {} : {
      networkRuleSet = {
        bypass = "AzureServices"
        ipRules = [
          for ip in var.allowed_ips : {
            value = ip
          }
        ]
      }
    },
    var.customer_managed_key == null ? {} : {
      encryptionWithCmk = {
        enforcement = "Enabled"
      }
    },
    var.semantic_search_sku == null ? {} : {
      semanticSearch = var.semantic_search_sku
    }
  )
}

resource "azapi_resource" "this" {
  type      = var.resource_types.search_search_services # TFFR6: do not inline the type string.
  parent_id = local.search_service_parent_id
  name      = var.name
  location  = var.location
  tags      = var.tags

  body = {
    sku = {
      name = var.sku
    }
    properties = local.search_service_properties
  }

  dynamic "identity" {
    for_each = local.identity_type == null ? [] : [local.identity_type]

    content {
      type         = identity.value
      identity_ids = var.managed_identities.user_assigned_resource_ids
    }
  }

  # TFFR4: required. Export only computed values the module needs for outputs or child resources.
  response_export_values = [
    "identity.principalId",
    "properties.privateEndpointConnections",
    "properties.provisioningState",
    "properties.status",
    "properties.statusDetails",
  ]

  # TFFR5: required. Keep empty unless testing proves a body property must ForceNew.
  # name/location/parent_id are already top-level replacement inputs.
  replace_triggers_refs = []

  # TFFR7: consumer-configurable AzAPI retry behavior.
  dynamic "retry" {
    for_each = var.retry == null ? [] : [var.retry]

    content {
      error_message_regex  = retry.value.error_message_regex
      interval_seconds     = retry.value.interval_seconds
      max_interval_seconds = retry.value.max_interval_seconds
    }
  }

  # TFFR7: consumer-configurable AzAPI operation timeouts.
  dynamic "timeouts" {
    for_each = var.timeouts == null ? [] : [var.timeouts]

    content {
      create = timeouts.value.create
      read   = timeouts.value.read
      update = timeouts.value.update
      delete = timeouts.value.delete
    }
  }
}
```

If you want module-owned defaults for known transient Search RP failures while still letting consumers override them, normalize `var.retry` first and feed the normalized local to the dynamic block:

```hcl
locals {
  retry = var.retry == null ? null : {
    error_message_regex  = coalesce(var.retry.error_message_regex, ["AnotherOperationInProgress", "ResourceGroupNotFound"])
    interval_seconds     = coalesce(var.retry.interval_seconds, 10)
    max_interval_seconds = coalesce(var.retry.max_interval_seconds, 60)
  }
}
```

Then change the block to `for_each = local.retry == null ? [] : [local.retry]`.

## 2. Required module-level variables: `resource_types`, `retry`, `timeouts`

Put these in `variables.tf`. This is the minimum for the primary Search Service migration.

```hcl
variable "resource_types" {
  type = object({
    search_search_services = optional(string, "Microsoft.Search/searchServices@2024-06-01-preview")
  })
  default     = {}
  nullable    = false
  description = <<DESCRIPTION
(Optional, TFFR6) AzAPI resource types used by this module. Keys are the snake_case form of the ARM type with `Microsoft.` removed and the provider rendered as one lowercase token. Override individual entries to pin a different API version.
DESCRIPTION
}

variable "retry" {
  type = object({
    error_message_regex  = optional(list(string))
    interval_seconds     = optional(number)
    max_interval_seconds = optional(number)
  })
  default     = null
  description = "(Optional, TFFR7) Retry configuration applied to every AzAPI resource managed by this module."
}

variable "timeouts" {
  type = object({
    create = optional(string)
    read   = optional(string)
    update = optional(string)
    delete = optional(string)
  })
  default     = null
  description = "(Optional, TFFR7) Per-operation timeouts applied to every AzAPI resource managed by this module. Values are Terraform duration strings such as `30m` or `1h`."
}
```

The primary resource consumes them here:

```hcl
resource "azapi_resource" "this" {
  type = var.resource_types.search_search_services

  dynamic "retry" {
    for_each = var.retry == null ? [] : [var.retry]
    content {
      error_message_regex  = retry.value.error_message_regex
      interval_seconds     = retry.value.interval_seconds
      max_interval_seconds = retry.value.max_interval_seconds
    }
  }

  dynamic "timeouts" {
    for_each = var.timeouts == null ? [] : [var.timeouts]
    content {
      create = timeouts.value.create
      read   = timeouts.value.read
      update = timeouts.value.update
      delete = timeouts.value.delete
    }
  }
}
```

When you also migrate the standard interfaces to AzAPI, expand `resource_types` to include every AzAPI type the module uses, for example:

```hcl
variable "resource_types" {
  type = object({
    authorization_locks            = optional(string, "Microsoft.Authorization/locks@2020-05-01")
    authorization_role_assignments = optional(string, "Microsoft.Authorization/roleAssignments@2022-04-01")
    insights_diagnostic_settings   = optional(string, "Microsoft.Insights/diagnosticSettings@2021-05-01-preview")
    network_private_endpoints      = optional(string, "Microsoft.Network/privateEndpoints@2024-05-01")
    network_private_endpoints_private_dns_zone_groups = optional(string, "Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2024-05-01")
    search_search_services         = optional(string, "Microsoft.Search/searchServices@2024-06-01-preview")
  })
  default     = {}
  nullable    = false
  description = "(Optional, TFFR6) AzAPI resource types used by this module."
}
```

## 3. State migration so consumers do not see destroy/create

Do not just replace HCL and publish. Terraform state currently contains an `azurerm_search_service.this` instance. If state is not migrated to the `azapi_resource.this` address and schema, plans will try to destroy/create or will fail during refresh.

Recommended workflow for module authors:

```bash
# In a root configuration that calls the module, typically examples/default.
terraform init
terraform apply

# Microsoft-supported migration tool direction is explicit.
aztfmigrate plan -to azapi
aztfmigrate migrate -to azapi

# Must be clean before porting the generated HCL back into the module.
terraform plan
```

Tool caveats:

- `aztfmigrate` operates on a root Terraform configuration with applied state. It does not directly migrate a resource declared inside a child module repository in isolation.
- For AVM module development, run it against an example/root module that calls `terraform-azurerm-avm-res-search-searchservice`, inspect the generated AzAPI HCL/state transform, then port the relevant HCL back to the module.
- The tool may generate inline type strings and provider-centric HCL. Before committing, normalize to AVM requirements: `var.resource_types`, `response_export_values`, `replace_triggers_refs`, `var.retry`, `var.timeouts`, snake_case variables, and discrete outputs.
- Keep a state backup before migration. Consumers should run the migration in their own root configurations and require a no-op `terraform plan` before applying.
- A `moved` block is useful release documentation and helps Terraform understand the address change, but cross-provider/schema migration still needs validation; do not assume a moved block alone transforms AzureRM state into AzAPI state for every consumer.

Include a moved block in the module for at least one minor release:

```hcl
moved {
  from = azurerm_search_service.this
  to   = azapi_resource.this
}
```

For existing consumers, release notes should say:

1. Upgrade to the migration release in a branch.
2. Back up state.
3. Run the AzureRM-to-AzAPI migration from the root configuration that instantiates the module, or use an equivalent import/state-move workflow validated by `terraform plan`.
4. Confirm the plan is no-op for the Search service before applying unrelated changes.

If `aztfmigrate` cannot be used in a particular consumer environment, the fallback is an explicit state operation/import workflow in the root module: remove the old AzureRM state binding only after the AzAPI resource can be imported at the same Azure resource ID, then verify no resource replacement is planned. Treat this as an advanced/manual path and test it in a copy of state first.

## 4. Version bump

This warrants a breaking-change release, so bump the minor segment under AVM's pre-GA `0.x.y` rule.

Examples:

- `0.2.3` -> `0.3.0`
- `0.4.0` -> `0.5.0`

Do not publish `1.0.0`; `SNFR12` says AVM modules remain `0.x.y` until AVM GA guidance changes. Even if the input interface is mostly compatible, changing the primary provider/state schema and requiring a consumer state-migration step is operationally breaking and must be called out clearly in release notes.

## 5. Standard interfaces: keep variables, migrate implementation to AzAPI

The stance from the loaded skills is explicit: keep the standard AVM interfaces, but migrate their implementation resources to AzAPI too.

- Keep exact variable names and schemas: `lock`, `role_assignments`, `diagnostic_settings`, `private_endpoints`, plus `tags`, `managed_identities`, and `customer_managed_key` where supported (`RMFR4`/`RMFR5`).
- Do not use AzureRM as a convenience provider for interface resources. `TFFR3` only permits AzureRM when no AzAPI equivalent exists.
- Locks, role assignments, diagnostic settings, and private endpoints all have ARM/AzAPI resource types, so they should become AzAPI in migrated modules.
- Existing AVM modules that still use `azurerm_management_lock`, `azurerm_role_assignment`, `azurerm_monitor_diagnostic_setting`, or `azurerm_private_endpoint` are legacy migration debt, not a current pattern to copy.

Example AzAPI lock implementation:

```hcl
resource "azapi_resource" "lock" {
  count = var.lock == null ? 0 : 1

  type      = var.resource_types.authorization_locks
  parent_id = azapi_resource.this.id
  name      = coalesce(var.lock.name, "lock-${var.name}")

  body = {
    properties = {
      level = var.lock.kind
      notes = var.lock.kind == "CanNotDelete" ? "Cannot delete the resource or its child resources." : "Cannot delete or modify the resource or its child resources."
    }
  }

  response_export_values = []
  replace_triggers_refs  = []

  dynamic "retry" {
    for_each = var.retry == null ? [] : [var.retry]
    content {
      error_message_regex  = retry.value.error_message_regex
      interval_seconds     = retry.value.interval_seconds
      max_interval_seconds = retry.value.max_interval_seconds
    }
  }

  dynamic "timeouts" {
    for_each = var.timeouts == null ? [] : [var.timeouts]
    content {
      create = timeouts.value.create
      read   = timeouts.value.read
      update = timeouts.value.update
      delete = timeouts.value.delete
    }
  }
}
```

Example AzAPI diagnostic setting implementation:

```hcl
resource "azapi_resource" "diagnostic_setting" {
  for_each = var.diagnostic_settings

  type      = var.resource_types.insights_diagnostic_settings
  parent_id = azapi_resource.this.id
  name      = coalesce(each.value.name, "diag-${var.name}")

  body = {
    properties = {
      workspaceId               = each.value.workspace_resource_id
      storageAccountId          = each.value.storage_account_resource_id
      eventHubAuthorizationRuleId = each.value.event_hub_authorization_rule_resource_id
      eventHubName              = each.value.event_hub_name
      marketplacePartnerId      = each.value.marketplace_partner_resource_id
      logAnalyticsDestinationType = each.value.log_analytics_destination_type

      logs = concat(
        [
          for category in each.value.log_categories : {
            category = category
            enabled  = true
          }
        ],
        [
          for group in each.value.log_groups : {
            categoryGroup = group
            enabled       = true
          }
        ]
      )

      metrics = [
        for category in each.value.metric_categories : {
          category = category
          enabled  = true
        }
      ]
    }
  }

  response_export_values = []
  replace_triggers_refs  = []

  dynamic "retry" {
    for_each = var.retry == null ? [] : [var.retry]
    content {
      error_message_regex  = retry.value.error_message_regex
      interval_seconds     = retry.value.interval_seconds
      max_interval_seconds = retry.value.max_interval_seconds
    }
  }

  dynamic "timeouts" {
    for_each = var.timeouts == null ? [] : [var.timeouts]
    content {
      create = timeouts.value.create
      read   = timeouts.value.read
      update = timeouts.value.update
      delete = timeouts.value.delete
    }
  }
}
```

Example AzAPI role assignment shape:

```hcl
resource "azapi_resource" "role_assignment" {
  for_each = var.role_assignments

  type      = var.resource_types.authorization_role_assignments
  parent_id = azapi_resource.this.id
  name      = uuidv5(azapi_resource.this.id, each.key)

  body = {
    properties = {
      roleDefinitionId = strcontains(lower(each.value.role_definition_id_or_name), "/providers/microsoft.authorization/roledefinitions/") ? each.value.role_definition_id_or_name : "${azapi_resource.this.id}/providers/Microsoft.Authorization/roleDefinitions/${each.value.role_definition_id_or_name}"
      principalId      = each.value.principal_id
      principalType    = each.value.principal_type
      description      = each.value.description
      condition        = each.value.condition
      conditionVersion = each.value.condition_version
      delegatedManagedIdentityResourceId = each.value.delegated_managed_identity_resource_id
    }
  }

  response_export_values = []
  replace_triggers_refs  = []

  dynamic "retry" {
    for_each = var.retry == null ? [] : [var.retry]
    content {
      error_message_regex  = retry.value.error_message_regex
      interval_seconds     = retry.value.interval_seconds
      max_interval_seconds = retry.value.max_interval_seconds
    }
  }

  dynamic "timeouts" {
    for_each = var.timeouts == null ? [] : [var.timeouts]
    content {
      create = timeouts.value.create
      read   = timeouts.value.read
      update = timeouts.value.update
      delete = timeouts.value.delete
    }
  }
}
```

Note: for role assignments, if the input is a role **name** rather than a role definition resource ID, you still need the same name-to-ID lookup behavior the module has today. The snippet above shows the AzAPI resource shape but should be paired with the module's existing role-definition lookup logic rather than guessing GUIDs from display names.

Private endpoints should likewise keep the AVM `private_endpoints` variable schema but use `Microsoft.Network/privateEndpoints` and, when managed, `Microsoft.Network/privateEndpoints/privateDnsZoneGroups`. The module must not create the VNet, subnet, or Private DNS zones; consumers pass their IDs.

## Practical migration checklist

1. Add/pin `azapi` in `terraform.tf` and remove `azurerm` unless a documented `TFFR3` exception remains.
2. Add `resource_types`, `retry`, and `timeouts` variables.
3. Replace `azurerm_search_service.this` with `azapi_resource.this` as above.
4. Update outputs to use discrete AzAPI values, e.g. `azapi_resource.this.id`, `azapi_resource.this.name`, `try(azapi_resource.this.output.identity.principalId, null)`. Do not expose the full AzAPI output object.
5. Migrate standard interface implementation resources to AzAPI, preserving their variable schemas.
6. Use `aztfmigrate` from a root/example configuration to validate state migration, then document consumer steps.
7. Add release notes for a breaking `0.x.0` minor bump and require consumers to verify a no-op plan.

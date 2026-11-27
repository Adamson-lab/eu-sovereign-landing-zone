resource "azurerm_policy_definition" "eu_locations" {
  name                = "${var.prefix}-deny-non-eu"
  policy_type         = "Custom"
  mode                = "Indexed"
  display_name        = "SOV: Deny resources outside approved EU locations"
  management_group_id = azurerm_management_group.root.id
  parameters          = jsonencode(jsondecode(file("${path.module}/../../policies/azure/allowed-locations-eu.json")).properties.parameters)
  policy_rule         = jsonencode(jsondecode(file("${path.module}/../../policies/azure/allowed-locations-eu.json")).properties.policyRule)
}
resource "azurerm_policy_definition" "storage_cmk" {
  name                = "${var.prefix}-storage-cmk-private"
  policy_type         = "Custom"
  mode                = "Indexed"
  display_name        = "SOV: Storage must use CMK and no public network access"
  management_group_id = azurerm_management_group.root.id
  policy_rule         = jsonencode(jsondecode(file("${path.module}/../../policies/azure/storage-cmk-no-public.json")).properties.policyRule)
}

resource "azurerm_management_group_policy_assignment" "eu_locations" {
  name                 = "sov-eu-only"
  management_group_id  = azurerm_management_group.root.id
  policy_definition_id = azurerm_policy_definition.eu_locations.id
  enforce              = true
  parameters           = jsonencode({ allowedLocations = { value = local.allowed_locations } })
}
resource "azurerm_management_group_policy_assignment" "storage_cmk" {
  name                 = "sov-storage-cmk"
  management_group_id  = azurerm_management_group.regulated.id
  policy_definition_id = azurerm_policy_definition.storage_cmk.id
  enforce              = true
}

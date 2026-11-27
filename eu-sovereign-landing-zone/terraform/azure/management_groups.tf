resource "azurerm_management_group" "root" {
  display_name               = "${var.prefix}-root"
  name                       = "${var.prefix}-root"
  parent_management_group_id = "/providers/Microsoft.Management/managementGroups/${var.tenant_root_group_id}"
}
resource "azurerm_management_group" "platform" {
  display_name               = "Platform"
  name                       = "${var.prefix}-platform"
  parent_management_group_id = azurerm_management_group.root.id
}
resource "azurerm_management_group" "landing_zones" {
  display_name               = "Landing Zones"
  name                       = "${var.prefix}-lz"
  parent_management_group_id = azurerm_management_group.root.id
}
resource "azurerm_management_group" "regulated" {
  display_name               = "Regulated Workloads (restricted data)"
  name                       = "${var.prefix}-lz-regulated"
  parent_management_group_id = azurerm_management_group.landing_zones.id
}
resource "azurerm_management_group" "decommissioned" {
  display_name               = "Decommissioned"
  name                       = "${var.prefix}-decom"
  parent_management_group_id = azurerm_management_group.root.id
}

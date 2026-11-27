resource "azurerm_log_analytics_workspace" "sec" {
  name                       = "${var.prefix}-sec-law"
  location                   = azurerm_resource_group.hub.location
  resource_group_name        = azurerm_resource_group.hub.name
  sku                        = "PerGB2018"
  retention_in_days          = 365
  internet_ingestion_enabled = false
  internet_query_enabled     = false
  tags                       = var.tags
}
# Subscription activity log -> EU workspace (evidence for DORA Art.10 / NIS2 Art.23)
resource "azurerm_monitor_diagnostic_setting" "activity" {
  name                       = "activity-to-law"
  target_resource_id         = "/subscriptions/${var.platform_subscription_id}"
  log_analytics_workspace_id = azurerm_log_analytics_workspace.sec.id
  enabled_log { category = "Administrative" }
  enabled_log { category = "Policy" }
  enabled_log { category = "Security" }
}

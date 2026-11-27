output "cmk_vault_id"      { value = azurerm_key_vault.cmk.id }
output "storage_key_id"    { value = azurerm_key_vault_key.storage.versionless_id }
output "log_workspace_id"  { value = azurerm_log_analytics_workspace.sec.id }
output "spoke_subnet_id"   { value = azurerm_subnet.workload.id }

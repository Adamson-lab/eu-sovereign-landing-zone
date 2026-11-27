data "azurerm_client_config" "current" {}

# Customer-held root of trust. Premium SKU => HSM-protected keys.
resource "azurerm_key_vault" "cmk" {
  name                          = "${var.prefix}-cmk-${substr(md5(azurerm_resource_group.hub.id), 0, 6)}"
  location                      = azurerm_resource_group.hub.location
  resource_group_name           = azurerm_resource_group.hub.name
  tenant_id                     = data.azurerm_client_config.current.tenant_id
  sku_name                      = "premium"
  purge_protection_enabled      = true
  soft_delete_retention_days    = 90
  rbac_authorization_enabled    = true
  public_network_access_enabled = false
  network_acls {
    default_action = "Deny"
    bypass         = "None"
  }
  tags = var.tags
}

resource "azurerm_private_dns_zone" "vault" {
  name                = "privatelink.vaultcore.azure.net"
  resource_group_name = azurerm_resource_group.hub.name
  tags                = var.tags
}
resource "azurerm_private_dns_zone_virtual_network_link" "vault_hub" {
  name                  = "hub"
  resource_group_name   = azurerm_resource_group.hub.name
  private_dns_zone_name = azurerm_private_dns_zone.vault.name
  virtual_network_id    = azurerm_virtual_network.hub.id
}
resource "azurerm_private_endpoint" "cmk" {
  name                = "${var.prefix}-cmk-pe"
  location            = azurerm_resource_group.hub.location
  resource_group_name = azurerm_resource_group.hub.name
  subnet_id           = azurerm_subnet.private_endpoints.id
  private_service_connection {
    name                           = "cmk"
    private_connection_resource_id = azurerm_key_vault.cmk.id
    subresource_names              = ["vault"]
    is_manual_connection           = false
  }
  private_dns_zone_group {
    name                 = "vault"
    private_dns_zone_ids = [azurerm_private_dns_zone.vault.id]
  }
  tags = var.tags
}

# Optional: single-tenant FIPS 140-3 L3 HSM. Requires one-time security-domain
# activation (see docs/RUNBOOK_KEY_CEREMONY.md) before it is usable.
resource "azurerm_key_vault_managed_hardware_security_module" "hsm" {
  count                      = var.enable_managed_hsm ? 1 : 0
  name                       = "${var.prefix}-mhsm-${substr(md5(azurerm_resource_group.hub.id), 0, 6)}"
  location                   = azurerm_resource_group.hub.location
  resource_group_name        = azurerm_resource_group.hub.name
  sku_name                   = "Standard_B1"
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  admin_object_ids           = var.admin_object_ids
  purge_protection_enabled   = true
  soft_delete_retention_days = 90
  public_network_access_enabled = false
  tags                       = var.tags
}

# Key for storage-account CMK: RSA-HSM, auto-rotation, expires so stale keys are noisy.
resource "azurerm_role_assignment" "tf_crypto_officer" {
  scope                = azurerm_key_vault.cmk.id
  role_definition_name = "Key Vault Crypto Officer"
  principal_id         = data.azurerm_client_config.current.object_id
}
resource "azurerm_key_vault_key" "storage" {
  name         = "storage-cmk"
  key_vault_id = azurerm_key_vault.cmk.id
  key_type     = "RSA-HSM"
  key_size     = 3072
  key_opts     = ["wrapKey", "unwrapKey"]
  rotation_policy {
    automatic { time_before_expiry = "P30D" }
    expire_after         = "P365D"
    notify_before_expiry = "P60D"
  }
  depends_on = [azurerm_role_assignment.tf_crypto_officer]
}

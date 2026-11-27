# Same intent as tools/sovereignty_gate, for teams standardised on OPA/Conftest:
#   terraform show -json plan.out > plan.json && conftest test plan.json -p policies/rego
package sovereignty

import rego.v1

eu_regions := {"westeurope","northeurope","germanywestcentral","germanynorth","francecentral","francesouth","swedencentral","italynorth","polandcentral","spaincentral"}

after(rc) := rc.change.after

deny contains msg if {
	some rc in input.resource_changes
	startswith(rc.type, "azurerm_")
	loc := lower(replace(after(rc).location, " ", ""))
	not eu_regions[loc]
	loc != "global"
	msg := sprintf("SOV-001 %s: location %s outside EU", [rc.address, loc])
}

deny contains msg if {
	some rc in input.resource_changes
	rc.type == "azurerm_key_vault"
	after(rc).sku_name != "premium"
	msg := sprintf("SOV-003 %s: Key Vault must be premium (HSM-backed)", [rc.address])
}

deny contains msg if {
	some rc in input.resource_changes
	rc.type == "azurerm_storage_account"
	object.get(after(rc), "public_network_access_enabled", true)
	msg := sprintf("SOV-002 %s: public network access enabled", [rc.address])
}

deny contains msg if {
	some rc in input.resource_changes
	rc.type == "azurerm_public_ip"
	msg := sprintf("SOV-005 %s: public IPs not permitted", [rc.address])
}

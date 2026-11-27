# ADR-0002: Key custody ladder by data classification
| Classification | Mechanism | Who can decrypt |
|---|---|---|
| Internal | Platform-managed keys | Provider + you |
| Confidential | CMK in Key Vault Premium (HSM-protected) | You, via provider KMS |
| Restricted (default here) | CMK in Managed HSM, single-tenant, security domain held by your key custodians | You; provider cannot export keys |
| Secret / sovereign-critical | **HYOK / external key manager** (Thales CipherTrust, Fortanix, Utimaco) on-prem or in a sovereign operator; provider only ever sees wrapped data keys | Only you — revoke the key and data is cryptographically gone |
**Trade-off:** each rung increases availability risk (lose the HSM security domain = lose data) and cost. Run the key ceremony with M-of-N custodians and test restore twice a year.

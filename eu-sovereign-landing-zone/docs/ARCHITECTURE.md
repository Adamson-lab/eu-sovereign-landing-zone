# Architecture

## The problem this solves
"Data in the EU" is not sovereignty. Executives are accountable for four distinct failure modes:

| Layer | Question the regulator/board asks | Control in this repo |
|---|---|---|
| **Data residency** | Where does it physically sit, including backups, logs, telemetry, state files? | SOV-001 (plan-time gate + Azure Policy deny at root MG + AWS SCP) |
| **Operational sovereignty** | Who can touch it — and from where? | Private-only endpoints, no public IPs (SOV-005), break-glass-only HSM admin group, EU-resident logging (SOV-008) |
| **Key custody** | Can the provider, or a foreign court order served on it, decrypt our data? | HSM-backed customer keys (SOV-003), Managed HSM option, key ceremony runbook, HYOK pattern in ADR-0002 |
| **Survivability / exit** | Can we leave in 90 days if the provider is compelled, sanctioned or fails? | `RUNBOOK_EXIT.md`, DORA Art. 28(8) exit-plan tests, portable IaC + policy layer |

## Topology
```
Tenant Root
└─ sov-root            [Policy: deny non-EU locations — enforce=true]
   ├─ sov-platform     hub: Firewall Premium, CMK Key Vault (+Managed HSM), Private DNS, EU Log Analytics
   ├─ sov-lz
   │  └─ sov-lz-regulated  [Policy: storage CMK + no public access]  spoke VNets, UDR 0.0.0.0/0 -> firewall
   └─ sov-decom
```
Egress: workload subnets have `default_outbound_access_enabled=false`, NSG denies Internet, UDR forces everything to the hub firewall (TLS inspection + IDPS in Deny mode).

## Three enforcement layers (defence in depth)
1. **Shift-left**: `sovereignty_gate` evaluates `terraform show -json` in the PR. Stdlib-only Python, runs in air-gapped agents. Rego twin for OPA shops.
2. **Preventive control plane**: Azure Policy (deny) at root management group; AWS SCP for estates on AWS / the AWS European Sovereign Cloud.
3. **Evidence**: every pipeline run emits a SHA-256-stamped evidence pack mapped to DORA, NIS2, GDPR, EUCS, BSI C5, SecNumCloud. Store in immutable (WORM) EU storage.

## Honest limits (read before you sign off)
- **Policy ≠ jurisdiction.** If the provider's parent is subject to the US CLOUD Act, EU region + CMK reduces exposure but does not remove legal-compulsion risk. For the highest classifications, use HYOK/external key manager (ADR-0002) or a sovereign-operated offering (S3NS, Bleu, Delos, AWS European Sovereign Cloud, STACKIT, OVHcloud) — the policy layer here ports to those.
- **Control-plane metadata/support access** typically still involves provider staff; negotiate customer-lockbox/EU-resident-support terms contractually.
- Entra ID / identity tenant location and Microsoft support telemetry are outside Terraform's reach — see the checklist in `REGULATORY_MAPPING.md`.
- Terraform code here is validated for syntax intent but **must be `terraform validate`d and planned in a non-production tenant** before use; Azure resource names/regions and SKU availability vary per tenant and over time.

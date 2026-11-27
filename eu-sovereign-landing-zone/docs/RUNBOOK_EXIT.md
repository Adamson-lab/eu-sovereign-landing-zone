# Runbook: Stressed exit from the primary cloud (DORA Art. 28(8))
**Triggers:** legal compulsion that conflicts with EU law, sanctions/export controls, sustained provider failure, regulator instruction, loss of provider trust.
**Targets:** Tier-1 (payments/core ledger) RTO 72h, Tier-2 RTO 30d, full exit 12-18 months (planned) — set your own and test them.

## Phase 0 — Always-on readiness
1. Weekly: replicate encrypted backups (customer keys) to a second EU operator's object store.
2. IaC portability: network/identity/policy layer is Terraform + OPA; app layer on Kubernetes/containers where possible. Track proprietary-service dependencies in the Register of Information.
3. Keys: HYOK keys live outside the provider; Managed HSM backup + security domain escrowed with custodians in a second jurisdiction-neutral EU location.

## Phase 1 — Decision (hour 0-4)
CISO, GC, CIO, DPO convene. Regulator pre-notification per NIS2/DORA timelines (initial notice within 24h where an incident is declared).

## Phase 2 — Contain (hour 4-24)
- Revoke provider access to keys (disable key / rotate wrapping key) for Restricted data.
- Freeze non-essential change; snapshot logs to WORM storage.

## Phase 3 — Restore (hour 24-72 for Tier-1)
1. `terraform apply` the target-provider landing-zone equivalent (policy gate identical).
2. Restore data from second-operator backups; unwrap with customer keys.
3. Cut over DNS/traffic; run reconciliation checks.

## Phase 4 — Prove
Evidence pack + timeline to regulator; post-incident review; update exit plan. **Test annually; an untested exit plan is a finding.**

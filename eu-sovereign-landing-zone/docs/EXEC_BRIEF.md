# One-page brief for the C-suite
**Decision requested:** Fund a policy-enforced EU landing zone as the only approved path for restricted data.
**Risk retired:** (1) regulator finding for uncontrolled data location/third-party concentration; (2) inability to evidence controls on demand; (3) unrecoverable dependency on a single foreign-parented provider.
**What you get in 90 days:** deny-by-default EU guardrails at tenant root; customer-held HSM keys; private-only network with single audited egress; automated, hash-stamped evidence for DORA/NIS2/GDPR; a tested exit runbook.
**What it does not do:** it does not change the provider's legal jurisdiction. For classifications where that matters, ADR-0002's HYOK rung or a sovereign-operated cloud is required — the same gate and evidence pipeline apply.
**KPIs:** % workloads in regulated MG · open exceptions & age (max 90d) · key-restore test pass rate · exit-plan test date · mean time to produce evidence (target < 1 hour).
**Indicative run cost (Azure, West-EU-class prices, verify):** Firewall Premium ≈ USD 1.8k/mo, Managed HSM ≈ USD 3k/mo, Log Analytics by volume.

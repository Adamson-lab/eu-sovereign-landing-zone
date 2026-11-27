# eu-sovereign-landing-zone

A deployable, policy-enforced **EU sovereign cloud landing zone** for regulated organisations (banks, insurers, public sector, critical infrastructure) — with the engineering controls **and** the evidence auditors ask for under **DORA, NIS2, GDPR Ch. V, EUCS/C5/SecNumCloud**.

> Sovereignty is four problems, not one: **residency, operational control, key custody, exit.** This repo addresses all four and is explicit about what code cannot fix (see `docs/ARCHITECTURE.md` → *Honest limits*).

## Try it in 60 seconds (no cloud account)
```bash
make demo
```
Runs the unit tests, passes a compliant plan, fails a deliberately bad one (14 violations incl. US-region resource, public storage, non-HSM key vault, expired exception), and produces a hash-stamped evidence pack in `build/evidence.md`.

## Deploy it
```bash
cp terraform/azure/terraform.tfvars.example terraform/azure/terraform.tfvars   # edit
make plan        # terraform plan -> JSON -> sovereignty gate (strict EU-only)
cd terraform/azure && terraform apply tfplan
```
Provisions: management-group hierarchy, root-level **deny non-EU** policy, regulated-MG storage CMK/private policy, hub-spoke network with Firewall Premium as sole egress, HSM-backed CMK vault behind Private Link (+ optional Managed HSM), key rotation policy, EU-resident 365-day security log workspace.

## What's inside
| Path | Purpose |
|---|---|
| `terraform/azure/` | Landing zone IaC |
| `policies/azure/`, `policies/aws/` | Preventive control-plane guardrails (Azure Policy deny; AWS SCP incl. EU Sovereign Cloud `eusc-*`) |
| `policies/rego/` | OPA/Conftest twin of the gate |
| `tools/sovereignty_gate/` | Zero-dependency plan evaluator (rules SOV-001…008), exit code for CI |
| `tools/evidence/` | Evidence pack generator with regulatory mapping (`controls.json`) |
| `.github/workflows/ci.yml` | PR pipeline: OIDC login (no stored secrets) → plan → gate → evidence artifact |
| `docs/` | Architecture, ADRs, regulatory mapping, exit runbook, key ceremony, exec brief |

## Rules
`SOV-001` EU-only location · `002` storage private + TLS1.2 · `003` HSM/CMK key custody · `005` no public IPs/Internet-inbound · `006` classification/owner tags · `007` time-boxed exceptions (≤90d) · `008` EU telemetry, 365-day retention.

## Status & honesty
- `tools/` and `tests/` are executed and tested (6 tests). 
- Terraform has **not** been applied against a live tenant by the author of this scaffold; run `terraform validate` and a non-prod plan first, and pin provider versions. Treat names/SKUs as starting points.
- Not legal advice. Map evidence to the scheme and supervisor you answer to.

## Roadmap (PRs welcome)
Entra Conditional Access + PIM module · AWS Control Tower / EU Sovereign Cloud Terraform twin · STACKIT/OVH/S3NS adapters · Defender for Cloud + Sentinel EU workspace analytics · automated DORA Register of Information export · scheduled drift scan → evidence.

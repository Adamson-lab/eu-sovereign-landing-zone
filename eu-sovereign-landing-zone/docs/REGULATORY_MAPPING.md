# Regulatory mapping (engineering view — not legal advice)

| Regulation | Applies to | What it demands that this repo evidences |
|---|---|---|
| **DORA** (Reg. 2022/2554, applied 17 Jan 2025) | Banks, insurers, investment firms, and their critical ICT providers | ICT risk framework (Art. 5-6), logging & detection (Art. 10), third-party risk, register of information, exit strategies (Art. 28), contract terms for data location (Art. 30) → SOV-001/007/008, `RUNBOOK_EXIT.md` |
| **NIS2** (Dir. 2022/2555) | Essential/important entities incl. energy, transport, banking, public administration | Art. 21 risk-management measures (encryption, access control, supply chain), Art. 23 incident reporting (24h/72h) → SOV-002/003/005/008 |
| **GDPR Ch. V** | Any personal data | Transfers outside EEA (Art. 44-49), security of processing (Art. 32). Post-*Schrems II*: supplementary measures = customer-held keys → SOV-003 |
| **EUCS / BSI C5 / SecNumCloud / ENS** | Public-sector & regulated procurement | Sovereignty and key-management criteria; map your evidence to the scheme your regulator names |
| **EBA Outsourcing / ECB cloud guide** | Banks | Concentration risk, exit plans, audit rights |

## Checklist of things Terraform cannot enforce (assign owners)
- [ ] Entra ID tenant data location is EU (set at tenant creation; verify)
- [ ] Support tickets/diagnostics: EU Data Boundary + customer lockbox enabled
- [ ] Contract: audit/access rights for regulator (DORA Art. 30), sub-processor list, government-access request notification clause
- [ ] Register of Information populated (DORA Art. 28(3))
- [ ] Annual exit-plan tabletop; evidence stored
- [ ] Break-glass accounts: FIDO2, physical safe, alerts on use

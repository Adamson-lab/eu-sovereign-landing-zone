# ADR-0003: Exceptions expire
Any resource may bypass a rule only with tags `sov_exception=<ticket>` and `sov_exception_expiry=<date ≤ 90 days>`. Expired, malformed or >90-day exceptions fail with SOV-007 and do NOT exempt the resource. This turns "temporary" waivers into a visible, auditable queue (DORA Art. 6 governance).

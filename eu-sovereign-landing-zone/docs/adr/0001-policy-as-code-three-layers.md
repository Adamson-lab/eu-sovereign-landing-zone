# ADR-0001: Enforce sovereignty at plan time, control plane, and evidence time
**Status:** Accepted
**Context:** Azure Policy alone fails after the fact for non-ARM changes and is invisible to PR authors; pipeline checks alone are bypassed by portal changes.
**Decision:** Gate in CI (fast feedback) + deny policy at root management group (cannot be bypassed by contributors) + evidence pack (audit).
**Consequences:** Rules are defined in three places; `tests/` guards the Python gate and CI should diff intent against Rego/Policy JSON quarterly.

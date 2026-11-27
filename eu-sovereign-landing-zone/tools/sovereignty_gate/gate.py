#!/usr/bin/env python3
"""
sovereignty-gate: evaluates a `terraform show -json` plan against EU sovereignty rules.
Zero dependencies (stdlib only) so it runs in any CI runner or air-gapped build agent.

Exit codes: 0 = pass, 1 = violations found, 2 = usage/input error.
Exceptions: resources may carry tags sov_exception=<ticket> and
sov_exception_expiry=YYYY-MM-DD (max 90 days out). Expired/over-long exceptions FAIL.
"""
import argparse, datetime as dt, json, sys

EU_REGIONS = {
    # Azure
    "westeurope", "northeurope", "germanywestcentral", "germanynorth", "francecentral",
    "francesouth", "swedencentral", "swedensouth", "italynorth", "polandcentral",
    "spaincentral", "norwayeast", "norwaywest", "switzerlandnorth", "switzerlandwest",
}
# Note: Norway/Switzerland are EEA/adequacy, not EU. Strict mode removes them.
NON_EU_STRICT = {"norwayeast", "norwaywest", "switzerlandnorth", "switzerlandwest"}
AWS_EU_PREFIXES = ("eu-", "eusc-")  # eusc-* = AWS European Sovereign Cloud
REQUIRED_TAGS = ("data_classification", "sovereignty_zone", "owner")
MAX_EXCEPTION_DAYS = 90


def norm(loc):
    return str(loc).lower().replace(" ", "")


def tags_of(after):
    t = after.get("tags") or after.get("tags_all") or {}
    return t if isinstance(t, dict) else {}


def exception_state(tags, today):
    """Returns (is_valid_exception, problem_or_None)."""
    ticket, expiry = tags.get("sov_exception"), tags.get("sov_exception_expiry")
    if not ticket:
        return False, None
    try:
        exp = dt.date.fromisoformat(expiry or "")
    except ValueError:
        return False, "sov_exception present but sov_exception_expiry missing/invalid"
    if exp < today:
        return False, f"exception {ticket} expired on {exp}"
    if (exp - today).days > MAX_EXCEPTION_DAYS:
        return False, f"exception {ticket} exceeds {MAX_EXCEPTION_DAYS}-day maximum"
    return True, None


def check_resource(rc, strict, today):
    rtype, addr = rc["type"], rc["address"]
    after = (rc.get("change") or {}).get("after") or {}
    if "delete" in (rc.get("change") or {}).get("actions", []) and not after:
        return []
    v = []
    tags = tags_of(after)
    ok_exc, exc_problem = exception_state(tags, today)
    if exc_problem:
        v.append(("SOV-007", addr, exc_problem))

    def add(rule, msg, exceptable=True):
        if exceptable and ok_exc:
            return
        v.append((rule, addr, msg))

    # SOV-001 data residency
    allowed = EU_REGIONS - (NON_EU_STRICT if strict else set())
    loc = after.get("location")
    if rtype.startswith("azurerm_") and loc and norm(loc) not in allowed and norm(loc) != "global":
        add("SOV-001", f"location '{loc}' is outside the approved EU set")
    az = after.get("availability_zone")
    if rtype.startswith("aws_") and isinstance(az, str) and not az.startswith(AWS_EU_PREFIXES):
        add("SOV-001", f"availability_zone '{az}' is outside EU / EU Sovereign Cloud")

    # SOV-002 storage hardening
    if rtype == "azurerm_storage_account":
        if after.get("public_network_access_enabled", True):
            add("SOV-002", "public network access enabled")
        if str(after.get("min_tls_version", "TLS1_0")) != "TLS1_2":
            add("SOV-002", "min_tls_version must be TLS1_2")
        if after.get("allow_nested_items_to_be_public") is not False:
            add("SOV-002", "allow_nested_items_to_be_public must be false")

    # SOV-003 key custody
    if rtype == "azurerm_key_vault":
        if after.get("sku_name") != "premium":
            add("SOV-003", "Key Vault must be 'premium' (HSM-backed keys)")
        if not after.get("purge_protection_enabled"):
            add("SOV-003", "purge protection must be enabled")
        if after.get("public_network_access_enabled", True):
            add("SOV-003", "public network access enabled")
    if rtype == "aws_kms_key" and not after.get("enable_key_rotation"):
        add("SOV-003", "KMS key rotation must be enabled")
    if rtype == "aws_s3_bucket_server_side_encryption_configuration":
        blob = json.dumps(after)
        if "aws:kms" not in blob:
            add("SOV-003", "S3 bucket must use SSE-KMS with a customer-managed key")
    if rtype == "aws_db_instance" and not (after.get("storage_encrypted") and after.get("kms_key_id")):
        add("SOV-003", "RDS must be encrypted with a customer-managed KMS key")

    # SOV-005 no direct internet exposure
    if rtype in ("azurerm_public_ip", "aws_eip"):
        add("SOV-005", "public IP not permitted in regulated landing zone (use firewall/WAF front door)")
    if rtype == "azurerm_network_security_rule":
        if (after.get("direction") == "Inbound" and after.get("access") == "Allow"
                and after.get("source_address_prefix") in ("*", "0.0.0.0/0", "Internet")):
            add("SOV-005", "inbound allow from Internet")

    # SOV-006 governance tags
    if rtype.startswith(("azurerm_resource_group", "aws_s3_bucket", "aws_db_instance")) or rtype in (
            "azurerm_storage_account", "azurerm_key_vault", "azurerm_log_analytics_workspace"):
        missing = [t for t in REQUIRED_TAGS if t not in tags]
        if missing:
            add("SOV-006", f"missing required tags: {', '.join(missing)}")

    # SOV-008 telemetry sovereignty
    if rtype == "azurerm_log_analytics_workspace":
        if after.get("internet_ingestion_enabled", True):
            add("SOV-008", "internet ingestion must be disabled (use Private Link / AMPLS)")
        if (after.get("retention_in_days") or 0) < 365:
            add("SOV-008", "retention_in_days must be >= 365 (DORA/NIS2 evidence)")
    return v


def evaluate(plan, strict=False, today=None):
    today = today or dt.date.today()
    out = []
    for rc in plan.get("resource_changes", []):
        out.extend(check_resource(rc, strict, today))
    # Provider region check (AWS)
    for name, p in (plan.get("configuration", {}).get("provider_config", {}) or {}).items():
        reg = ((p.get("expressions") or {}).get("region") or {}).get("constant_value")
        if name.startswith("aws") and reg and not str(reg).startswith(AWS_EU_PREFIXES):
            out.append(("SOV-001", f"provider.{name}", f"provider region '{reg}' outside EU"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan", help="terraform show -json output file")
    ap.add_argument("--strict", action="store_true", help="EU-only: reject EEA/CH regions too")
    ap.add_argument("--json", dest="json_out", help="write machine-readable results here")
    ap.add_argument("--today", help="override date (YYYY-MM-DD) for testing")
    a = ap.parse_args(argv)
    try:
        plan = json.load(open(a.plan))
        today = dt.date.fromisoformat(a.today) if a.today else None
    except (OSError, ValueError) as e:
        print(f"input error: {e}", file=sys.stderr); return 2
    res = evaluate(plan, a.strict, today)
    if a.json_out:
        json.dump({"generated": dt.datetime.now(dt.timezone.utc).isoformat(), "strict": a.strict,
                   "violations": [dict(rule=r, resource=a_, message=m) for r, a_, m in res]},
                  open(a.json_out, "w"), indent=2)
    for r, a_, m in sorted(res):
        print(f"FAIL {r} {a_}: {m}")
    n = len(plan.get("resource_changes", []))
    print(f"\n{n} resource changes evaluated, {len(res)} violation(s).")
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main())

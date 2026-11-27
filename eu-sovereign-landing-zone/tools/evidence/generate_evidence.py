#!/usr/bin/env python3
"""Turns sovereignty_gate --json output into an auditor-ready Markdown evidence pack
(with SHA-256 of the inputs so the pack is tamper-evident when stored in WORM storage)."""
import hashlib, json, sys, datetime as dt, pathlib

def main(results_path, out_path, git_sha="unknown"):
    raw = pathlib.Path(results_path).read_bytes()
    res = json.loads(raw)
    controls = json.loads((pathlib.Path(__file__).parent / "controls.json").read_text())
    failing = {}
    for v in res["violations"]:
        failing.setdefault(v["rule"], []).append(v)
    L = ["# Sovereignty Control Evidence Pack", "",
         f"- Generated (UTC): {dt.datetime.now(dt.timezone.utc).isoformat()}",
         f"- Git commit: `{git_sha}`",
         f"- Mode: {'STRICT (EU-only)' if res.get('strict') else 'EU/EEA'}",
         f"- Input SHA-256: `{hashlib.sha256(raw).hexdigest()}`",
         f"- Overall: **{'FAIL' if failing else 'PASS'}**", "",
         "| Control | Status | Regulatory mapping |", "|---|---|---|"]
    for cid, c in controls.items():
        L.append(f"| {cid} {c['title']} | {'FAIL (%d)' % len(failing[cid]) if cid in failing else 'PASS'} | {'; '.join(c['maps_to'])} |")
    if failing:
        L += ["", "## Findings", ""]
        for cid, vs in sorted(failing.items()):
            for v in vs:
                L.append(f"- **{cid}** `{v['resource']}` — {v['message']}")
    pathlib.Path(out_path).write_text("\n".join(L) + "\n")
    print(f"wrote {out_path}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "unknown")

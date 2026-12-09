"""Firmware Control Evidence Audit. Offline review of synthetic JSON input."""

import argparse
import json
from pathlib import Path


def audit(doc):
    from provenance import evaluate_records
    if "evidence_policy" in doc:
        return evaluate_records(doc)
    results = []
    for control, expected in sorted(doc["required"].items()):
        if type(expected) is not bool:
            raise ValueError(f"expected Boolean for {control}")
        rows = [r for r in doc["observations"] if r["control"] == control
                and r.get("evidence") and type(r.get("value")) is bool]
        observed = {r["value"] for r in rows}
        if not observed:
            status, reason = "unknown", "no_evidence"
        elif len(observed) > 1:
            status, reason = "unknown", "conflicting_evidence"
        elif observed == {expected}:
            status, reason = "pass", "consistent"
        else:
            status, reason = "mismatch", "consistent"
        results.append({"control": control, "status": status, "reason": reason,
                        "evidence": sorted({r["evidence"] for r in rows})})
    return {"controls": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.manifest.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(f"{args.manifest}: {exc}")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

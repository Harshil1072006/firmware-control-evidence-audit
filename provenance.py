"""Model evidence admissibility before evaluating synthetic control observations."""

from collections import defaultdict
from datetime import datetime, timezone


def stamp(text):
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timezone required")
    return dt.astimezone(timezone.utc)


def evaluate_records(doc):
    policy = doc["evidence_policy"]
    now = stamp(policy["as_of"])
    allowed = set(policy["trusted_issuers"])
    artifacts = policy["subjects"]
    max_age_hours = policy["max_age_hours"]
    minimum = policy["minimum_independent_issuers"]
    if type(max_age_hours) is not int or max_age_hours < 0 or type(minimum) is not int or minimum < 1:
        raise ValueError("invalid freshness or quorum")
    if any(type(v) is not bool for v in doc["required"].values()):
        raise ValueError("required states must be Boolean")
    controls = defaultdict(list)
    ids = set()
    for row in doc["records"]:
        key = row["id"]
        if not key or key in ids:
            raise ValueError("empty or duplicate evidence id")
        ids.add(key)
        control = row["control"]
        if control not in doc["required"]:
            raise ValueError(f"evidence references undeclared control: {control!r}")
        controls[control].append(row)
    result = []
    for control, expected in sorted(doc["required"].items()):
        admissible, excluded = [], []
        for row in sorted(controls[control], key=lambda r: r["id"]):
            reasons = []
            age = (now - stamp(row["observed_at"])).total_seconds()
            if age < 0 or age > max_age_hours * 3600:
                reasons.append("outside_time_window")
            if row["issuer"] not in allowed:
                reasons.append("untrusted_issuer")
            if control not in artifacts or row["subject"] != artifacts[control]:
                reasons.append("subject_mismatch")
            if row["external_verification"] != "verified":
                reasons.append("verification_not_reported_as_verified")
            if type(row.get("value")) is not bool:
                reasons.append("missing_boolean_observation")
            if reasons:
                excluded.append({"id": row["id"], "reasons": reasons})
            else:
                admissible.append(row)
        values = {r["value"] for r in admissible}
        count = len({r["issuer"] for r in admissible})
        if len(values) > 1:
            outcome, reason = "unknown", "conflict"
        elif count < minimum:
            outcome, reason = "unknown", "insufficient_independent_evidence"
        else:
            outcome, reason = ("pass" if values == {expected} else "mismatch"), "quorum_met"
        result.append({"control": control, "status": outcome, "reason": reason, "expected": expected,
                       "independent_issuers": count, "admissible": [r["id"] for r in admissible], "excluded": excluded})
    return {"controls": result, "verification_mode": "synthetic_external_results_only"}

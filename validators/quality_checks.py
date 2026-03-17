# validators/quality_checks.py
# Data quality rules that mirror what you'd run on a real pipeline
# Null checks, type drift detection, referential integrity, range validation

from collections import defaultdict


def check_null_rate(records: list[dict], field: str, max_null_pct: float = 1.0) -> dict:
    """
    Checks what percentage of records have a null/empty value for a field.
    Returns a result dict with pass/fail + the actual rate.
    """
    if not records:
        return {"passed": False, "null_rate_pct": 100.0, "null_count": 0, "total": 0}

    null_count = sum(
        1 for r in records
        if r.get(field) is None or r.get(field) == ""
    )
    null_rate = round(100 * null_count / len(records), 2)

    return {
        "passed":       null_rate <= max_null_pct,
        "null_rate_pct": null_rate,
        "null_count":   null_count,
        "total":        len(records),
        "field":        field,
        "threshold_pct": max_null_pct,
    }


def check_type_consistency(records: list[dict], field: str) -> dict:
    """
    Detects if a field's type changes across records (type drift).
    E.g., userId is int in 99 records but string in 1.
    """
    if not records:
        return {"passed": True, "type_counts": {}, "dominant_type": None}

    type_counts: dict[str, int] = defaultdict(int)
    for r in records:
        val = r.get(field)
        type_counts[type(val).__name__] += 1

    dominant_type = max(type_counts, key=type_counts.__getitem__)
    drifted = sum(v for k, v in type_counts.items() if k != dominant_type)

    return {
        "passed":        drifted == 0,
        "type_counts":   dict(type_counts),
        "dominant_type": dominant_type,
        "drift_count":   drifted,
        "field":         field,
    }


def check_referential_integrity(
    child_records: list[dict],
    parent_records: list[dict],
    child_fk: str,
    parent_pk: str = "id",
) -> dict:
    """
    Verifies that every foreign key in child_records maps to a valid
    parent record. E.g., every comment.postId must exist in posts.
    """
    parent_ids = {r[parent_pk] for r in parent_records if parent_pk in r}
    orphans    = [
        r for r in child_records
        if r.get(child_fk) not in parent_ids
    ]

    return {
        "passed":       len(orphans) == 0,
        "orphan_count": len(orphans),
        "total_checked": len(child_records),
        "orphan_ids":   [r.get("id") for r in orphans[:10]],  # first 10 only
        "child_fk":     child_fk,
        "parent_pk":    parent_pk,
    }


def check_id_uniqueness(records: list[dict], id_field: str = "id") -> dict:
    """Checks that no two records share the same ID."""
    ids      = [r.get(id_field) for r in records if id_field in r]
    dupes    = {i for i in ids if ids.count(i) > 1}

    return {
        "passed":     len(dupes) == 0,
        "dupe_count": len(dupes),
        "dupe_ids":   list(dupes)[:10],
        "total":      len(records),
    }


def check_value_range(
    records: list[dict],
    field: str,
    min_val: int | float | None = None,
    max_val: int | float | None = None,
) -> dict:
    """
    Checks that numeric field values fall within expected bounds.
    Useful for catching data encoding bugs (e.g., negative IDs).
    """
    out_of_range = []
    for r in records:
        val = r.get(field)
        if val is None:
            continue
        try:
            v = float(val)
            if min_val is not None and v < min_val:
                out_of_range.append({"id": r.get("id"), "value": val})
            if max_val is not None and v > max_val:
                out_of_range.append({"id": r.get("id"), "value": val})
        except (TypeError, ValueError):
            pass

    return {
        "passed":        len(out_of_range) == 0,
        "violations":    len(out_of_range),
        "examples":      out_of_range[:5],
        "field":         field,
        "min_val":       min_val,
        "max_val":       max_val,
    }


def check_string_length(
    records: list[dict],
    field: str,
    min_len: int = 1,
    max_len: int = 10000,
) -> dict:
    """Checks string fields for suspiciously short or long values."""
    violations = []
    for r in records:
        val = r.get(field, "")
        if not isinstance(val, str):
            continue
        if len(val) < min_len or len(val) > max_len:
            violations.append({
                "id":     r.get("id"),
                "length": len(val),
                "value":  val[:50] + "..." if len(val) > 50 else val
            })

    return {
        "passed":      len(violations) == 0,
        "violations":  len(violations),
        "examples":    violations[:5],
        "field":       field,
    }


def check_boolean_distribution(records: list[dict], field: str) -> dict:
    """
    For boolean fields: checks the true/false distribution.
    A 100% true or 100% false rate can indicate a data bug.
    """
    true_count  = sum(1 for r in records if r.get(field) is True)
    false_count = sum(1 for r in records if r.get(field) is False)
    total       = true_count + false_count

    if total == 0:
        return {"passed": False, "detail": "No boolean values found", "field": field}

    true_pct = round(100 * true_count / total, 1)

    return {
        "passed":      0 < true_pct < 100,  # warn if all true or all false
        "true_pct":    true_pct,
        "false_pct":   round(100 - true_pct, 1),
        "true_count":  true_count,
        "false_count": false_count,
        "field":       field,
    }

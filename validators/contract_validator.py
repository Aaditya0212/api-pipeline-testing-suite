# validators/contract_validator.py
# API contract validation — verifies that the API response structure
# matches the agreed contract (field names, types, required fields)
# This is separate from schema validation — contracts are about structure,
# schemas are about values

from dataclasses import dataclass


@dataclass
class ContractRule:
    field:         str
    required:      bool        = True
    expected_type: type | None = None
    allowed_values: list | None = None


# ── Endpoint contracts ─────────────────────────────────────────

POST_CONTRACT = [
    ContractRule("id",     required=True,  expected_type=int),
    ContractRule("userId", required=True,  expected_type=int),
    ContractRule("title",  required=True,  expected_type=str),
    ContractRule("body",   required=True,  expected_type=str),
]

USER_CONTRACT = [
    ContractRule("id",       required=True,  expected_type=int),
    ContractRule("name",     required=True,  expected_type=str),
    ContractRule("username", required=True,  expected_type=str),
    ContractRule("email",    required=True,  expected_type=str),
    ContractRule("phone",    required=True,  expected_type=str),
    ContractRule("website",  required=True,  expected_type=str),
    ContractRule("address",  required=True,  expected_type=dict),
    ContractRule("company",  required=True,  expected_type=dict),
]

COMMENT_CONTRACT = [
    ContractRule("id",     required=True, expected_type=int),
    ContractRule("postId", required=True, expected_type=int),
    ContractRule("name",   required=True, expected_type=str),
    ContractRule("email",  required=True, expected_type=str),
    ContractRule("body",   required=True, expected_type=str),
]

TODO_CONTRACT = [
    ContractRule("id",        required=True, expected_type=int),
    ContractRule("userId",    required=True, expected_type=int),
    ContractRule("title",     required=True, expected_type=str),
    ContractRule("completed", required=True, expected_type=bool),
]

ALBUM_CONTRACT = [
    ContractRule("id",     required=True, expected_type=int),
    ContractRule("userId", required=True, expected_type=int),
    ContractRule("title",  required=True, expected_type=str),
]

CONTRACTS = {
    "posts":    POST_CONTRACT,
    "users":    USER_CONTRACT,
    "comments": COMMENT_CONTRACT,
    "todos":    TODO_CONTRACT,
    "albums":   ALBUM_CONTRACT,
}


def validate_contract(records: list[dict], contract: list[ContractRule]) -> dict:
    """
    Validates a list of records against a contract definition.
    Returns a structured result with per-field violation counts.
    """
    if not records:
        return {"passed": False, "detail": "No records to validate"}

    violations = []

    for rule in contract:
        missing_count    = 0
        wrong_type_count = 0
        wrong_value_count = 0

        for record in records:
            val = record.get(rule.field)

            if rule.required and rule.field not in record:
                missing_count += 1
                continue

            if val is None:
                if rule.required:
                    missing_count += 1
                continue

            if rule.expected_type and not isinstance(val, rule.expected_type):
                wrong_type_count += 1

            if rule.allowed_values and val not in rule.allowed_values:
                wrong_value_count += 1

        if missing_count or wrong_type_count or wrong_value_count:
            violations.append({
                "field":          rule.field,
                "missing":        missing_count,
                "wrong_type":     wrong_type_count,
                "wrong_value":    wrong_value_count,
                "expected_type":  rule.expected_type.__name__ if rule.expected_type else "any",
                "total_records":  len(records),
            })

    return {
        "passed":         len(violations) == 0,
        "violations":     violations,
        "rules_checked":  len(contract),
        "records_checked": len(records),
    }


def check_no_extra_fields(records: list[dict], contract: list[ContractRule]) -> dict:
    """
    Detects fields in the response that aren't in the contract.
    Useful for catching undocumented API changes.
    """
    contracted_fields = {rule.field for rule in contract}
    extra_fields      = set()

    for record in records:
        for key in record:
            if key not in contracted_fields:
                extra_fields.add(key)

    return {
        "passed":        len(extra_fields) == 0,
        "extra_fields":  list(extra_fields),
        "detail": (
            f"Found {len(extra_fields)} undocumented fields: {extra_fields}"
            if extra_fields else "No extra fields"
        ),
    }

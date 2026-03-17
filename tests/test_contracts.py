# tests/test_contracts.py
# API contract tests: verifies that the response structure matches
# the agreed contract for each endpoint — field names, types, required fields
# This catches breaking API changes before they reach production

import pytest
from utils.api_client import APIClient
from utils.result_store import ResultStore, TestResult
from validators.contract_validator import (
    CONTRACTS, validate_contract, check_no_extra_fields
)
from config.settings import ENDPOINTS

client = APIClient()


class TestPostsContract:

    def test_posts_contract(self):
        resp    = client.get(ENDPOINTS["posts"])
        assert resp.ok
        result  = validate_contract(resp.data, CONTRACTS["posts"])
        passed  = result["passed"]
        ResultStore.add(TestResult(
            test_name="posts_contract_validation",
            endpoint="/posts",
            status="PASS" if passed else "FAIL",
            category="contract",
            detail=(
                f"Contract passed for all {result['records_checked']} records"
                if passed
                else f"Violations: {result['violations']}"
            ),
            severity="critical" if not passed else "low",
        ))
        assert passed, f"Contract violations: {result['violations']}"

    def test_posts_no_undocumented_fields(self):
        resp   = client.get(ENDPOINTS["posts"])
        assert resp.ok
        result = check_no_extra_fields(resp.data, CONTRACTS["posts"])
        ResultStore.add(TestResult(
            test_name="posts_no_extra_fields",
            endpoint="/posts",
            status="PASS" if result["passed"] else "WARN",
            category="contract",
            detail=result["detail"],
            severity="medium" if not result["passed"] else "low",
        ))
        # warn only — extra fields can be additive and non-breaking
        if not result["passed"]:
            print(f"\nWARN: {result['detail']}")


class TestUsersContract:

    def test_users_contract(self):
        resp   = client.get(ENDPOINTS["users"])
        assert resp.ok
        result = validate_contract(resp.data, CONTRACTS["users"])
        passed = result["passed"]
        ResultStore.add(TestResult(
            test_name="users_contract_validation",
            endpoint="/users",
            status="PASS" if passed else "FAIL",
            category="contract",
            detail=(
                f"All {result['records_checked']} user records passed contract"
                if passed
                else f"Violations: {result['violations']}"
            ),
            severity="critical" if not passed else "low",
        ))
        assert passed, f"Contract violations: {result['violations']}"


class TestCommentsContract:

    def test_comments_contract(self):
        resp   = client.get(ENDPOINTS["comments"])
        assert resp.ok
        result = validate_contract(resp.data, CONTRACTS["comments"])
        passed = result["passed"]
        ResultStore.add(TestResult(
            test_name="comments_contract_validation",
            endpoint="/comments",
            status="PASS" if passed else "FAIL",
            category="contract",
            detail=(
                f"All {result['records_checked']} comment records passed contract"
                if passed
                else f"Violations: {result['violations']}"
            ),
            severity="critical" if not passed else "low",
        ))
        assert passed, f"Contract violations: {result['violations']}"


class TestTodosContract:

    def test_todos_contract(self):
        resp   = client.get(ENDPOINTS["todos"])
        assert resp.ok
        result = validate_contract(resp.data, CONTRACTS["todos"])
        passed = result["passed"]
        ResultStore.add(TestResult(
            test_name="todos_contract_validation",
            endpoint="/todos",
            status="PASS" if passed else "FAIL",
            category="contract",
            detail=(
                f"All {result['records_checked']} todo records passed contract"
                if passed
                else f"Violations: {result['violations']}"
            ),
            severity="high" if not passed else "low",
        ))
        assert passed, f"Contract violations: {result['violations']}"


class TestAlbumsContract:

    def test_albums_contract(self):
        resp   = client.get(ENDPOINTS["albums"])
        assert resp.ok
        result = validate_contract(resp.data, CONTRACTS["albums"])
        passed = result["passed"]
        ResultStore.add(TestResult(
            test_name="albums_contract_validation",
            endpoint="/albums",
            status="PASS" if passed else "FAIL",
            category="contract",
            detail=(
                f"All {result['records_checked']} album records passed contract"
                if passed
                else f"Violations: {result['violations']}"
            ),
            severity="high" if not passed else "low",
        ))
        assert passed, f"Contract violations: {result['violations']}"


class TestSingleRecordContracts:
    """Tests that individual record fetches also respect the contract."""

    @pytest.mark.parametrize("endpoint_key,record_id", [
        ("posts",    1),
        ("users",    1),
        ("comments", 1),
        ("todos",    1),
        ("albums",   1),
    ])
    def test_single_record_contract(self, endpoint_key, record_id):
        url    = f"{ENDPOINTS[endpoint_key]}/{record_id}"
        resp   = client.get(url)
        assert resp.ok and isinstance(resp.data, dict)
        result = validate_contract([resp.data], CONTRACTS[endpoint_key])
        passed = result["passed"]
        ResultStore.add(TestResult(
            test_name=f"{endpoint_key}_single_record_contract",
            endpoint=f"/{endpoint_key}/{record_id}",
            status="PASS" if passed else "FAIL",
            category="contract",
            detail=(
                f"Record id={record_id} passed contract"
                if passed
                else f"Violations: {result['violations']}"
            ),
            severity="high" if not passed else "low",
        ))
        assert passed, f"Contract violations for {endpoint_key}/{record_id}: {result['violations']}"

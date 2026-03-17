# tests/test_data_quality.py
# Data quality tests: null checks, type consistency, referential integrity
# This is where your QA + data engineering background shines together
# These tests catch the kind of issues that only show up in production data

import pytest
from utils.api_client import APIClient
from utils.result_store import ResultStore, TestResult
from validators.quality_checks import (
    check_null_rate,
    check_type_consistency,
    check_referential_integrity,
    check_id_uniqueness,
    check_value_range,
    check_string_length,
    check_boolean_distribution,
)
from config.settings import ENDPOINTS, MAX_NULL_RATE_PCT

client = APIClient()


def _get_data(endpoint_key: str) -> list:
    resp = client.get(ENDPOINTS[endpoint_key])
    assert resp.ok, f"Could not fetch {endpoint_key}"
    return resp.data


class TestNullRates:

    def test_posts_title_null_rate(self):
        records = _get_data("posts")
        result  = check_null_rate(records, "title", MAX_NULL_RATE_PCT)
        ResultStore.add(TestResult(
            test_name="posts_title_null_rate",
            endpoint="/posts",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"title null rate: {result['null_rate_pct']}% ({result['null_count']}/{result['total']})",
            metric=f"{result['null_rate_pct']}%",
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"], f"title null rate {result['null_rate_pct']}% exceeded {MAX_NULL_RATE_PCT}%"

    def test_posts_body_null_rate(self):
        records = _get_data("posts")
        result  = check_null_rate(records, "body", MAX_NULL_RATE_PCT)
        ResultStore.add(TestResult(
            test_name="posts_body_null_rate",
            endpoint="/posts",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"body null rate: {result['null_rate_pct']}%",
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_users_email_null_rate(self):
        records = _get_data("users")
        result  = check_null_rate(records, "email", MAX_NULL_RATE_PCT)
        ResultStore.add(TestResult(
            test_name="users_email_null_rate",
            endpoint="/users",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"email null rate: {result['null_rate_pct']}%",
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"], f"email null rate exceeded threshold"

    def test_comments_email_null_rate(self):
        records = _get_data("comments")
        result  = check_null_rate(records, "email", MAX_NULL_RATE_PCT)
        ResultStore.add(TestResult(
            test_name="comments_email_null_rate",
            endpoint="/comments",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"email null rate: {result['null_rate_pct']}% across {result['total']} comments",
            metric=f"{result['null_rate_pct']}%",
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_todos_title_null_rate(self):
        records = _get_data("todos")
        result  = check_null_rate(records, "title", MAX_NULL_RATE_PCT)
        ResultStore.add(TestResult(
            test_name="todos_title_null_rate",
            endpoint="/todos",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"title null rate: {result['null_rate_pct']}%",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"]


class TestTypeConsistency:

    def test_posts_userId_type_consistent(self):
        records = _get_data("posts")
        result  = check_type_consistency(records, "userId")
        ResultStore.add(TestResult(
            test_name="posts_userId_type_consistency",
            endpoint="/posts",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"userId types: {result['type_counts']}, drift: {result.get('drift_count', 0)} records",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"], f"Type drift in userId: {result['type_counts']}"

    def test_todos_completed_type_consistent(self):
        records = _get_data("todos")
        result  = check_type_consistency(records, "completed")
        ResultStore.add(TestResult(
            test_name="todos_completed_type_consistency",
            endpoint="/todos",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"completed types: {result['type_counts']}",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_comments_postId_type_consistent(self):
        records = _get_data("comments")
        result  = check_type_consistency(records, "postId")
        ResultStore.add(TestResult(
            test_name="comments_postId_type_consistency",
            endpoint="/comments",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"postId types: {result['type_counts']}",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"]


class TestReferentialIntegrity:

    def test_comments_reference_valid_posts(self):
        posts    = _get_data("posts")
        comments = _get_data("comments")
        result   = check_referential_integrity(comments, posts, "postId", "id")
        ResultStore.add(TestResult(
            test_name="comments_postId_references_valid_posts",
            endpoint="/comments → /posts",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=(
                f"All {result['total_checked']} comments have valid postId references"
                if result["passed"]
                else f"{result['orphan_count']} orphaned comments found (postId not in posts)"
            ),
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"], f"Orphaned comments: {result['orphan_ids']}"

    def test_posts_reference_valid_users(self):
        users = _get_data("users")
        posts = _get_data("posts")
        result = check_referential_integrity(posts, users, "userId", "id")
        ResultStore.add(TestResult(
            test_name="posts_userId_references_valid_users",
            endpoint="/posts → /users",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=(
                f"All {result['total_checked']} posts have valid userId references"
                if result["passed"]
                else f"{result['orphan_count']} posts reference non-existent users"
            ),
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_todos_reference_valid_users(self):
        users = _get_data("users")
        todos = _get_data("todos")
        result = check_referential_integrity(todos, users, "userId", "id")
        ResultStore.add(TestResult(
            test_name="todos_userId_references_valid_users",
            endpoint="/todos → /users",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"{result['orphan_count']} orphaned todos" if not result["passed"] else "All todo userIds valid",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_albums_reference_valid_users(self):
        users  = _get_data("users")
        albums = _get_data("albums")
        result = check_referential_integrity(albums, users, "userId", "id")
        ResultStore.add(TestResult(
            test_name="albums_userId_references_valid_users",
            endpoint="/albums → /users",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"{result['orphan_count']} orphaned albums" if not result["passed"] else "All album userIds valid",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"]


class TestIdUniqueness:

    def test_posts_ids_unique(self):
        records = _get_data("posts")
        result  = check_id_uniqueness(records)
        ResultStore.add(TestResult(
            test_name="posts_id_uniqueness",
            endpoint="/posts",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"Duplicate IDs: {result['dupe_ids']}" if not result["passed"] else f"All {result['total']} IDs unique",
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_users_ids_unique(self):
        records = _get_data("users")
        result  = check_id_uniqueness(records)
        ResultStore.add(TestResult(
            test_name="users_id_uniqueness",
            endpoint="/users",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"Duplicate IDs: {result['dupe_ids']}" if not result["passed"] else "All user IDs unique",
            severity="critical" if not result["passed"] else "low",
        ))
        assert result["passed"]


class TestValueRanges:

    def test_posts_userId_positive(self):
        records = _get_data("posts")
        result  = check_value_range(records, "userId", min_val=1)
        ResultStore.add(TestResult(
            test_name="posts_userId_positive",
            endpoint="/posts",
            status="PASS" if result["passed"] else "FAIL",
            category="data_quality",
            detail=f"{result['violations']} records with userId < 1",
            severity="high" if not result["passed"] else "low",
        ))
        assert result["passed"]

    def test_todos_completed_distribution(self):
        records = _get_data("todos")
        result  = check_boolean_distribution(records, "completed")
        ResultStore.add(TestResult(
            test_name="todos_completed_distribution",
            endpoint="/todos",
            status="PASS" if result["passed"] else "WARN",
            category="data_quality",
            detail=f"completed=True: {result.get('true_pct')}%, completed=False: {result.get('false_pct')}%",
            metric=f"true={result.get('true_pct')}%",
            severity="low",
        ))
        # warn only — 100% true or false is suspicious but not a hard fail
        if not result["passed"]:
            pytest.warns(UserWarning, match="boolean distribution")

# tests/test_endpoints.py
# HTTP-level tests: status codes, response times, schema validation
# These are the first gate — if an endpoint doesn't respond correctly,
# nothing downstream matters

import pytest
from utils.api_client import APIClient
from utils.result_store import ResultStore, TestResult
from validators.schema_validator import (
    Post, User, Comment, Todo, Album, validate_list
)
from config.settings import ENDPOINTS, MAX_RESPONSE_TIME_MS

client = APIClient()


class TestPostsEndpoint:

    def test_posts_returns_200(self):
        resp = client.get(ENDPOINTS["posts"])
        passed = resp.status_code == 200
        ResultStore.add(TestResult(
            test_name="posts_returns_200",
            endpoint="/posts",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Expected 200, got {resp.status_code}",
            severity="critical" if not passed else "low",
        ))
        assert passed, f"Expected 200, got {resp.status_code}"

    def test_posts_response_time(self):
        resp = client.get(ENDPOINTS["posts"])
        passed = resp.response_time_ms <= MAX_RESPONSE_TIME_MS
        ResultStore.add(TestResult(
            test_name="posts_response_time",
            endpoint="/posts",
            status="PASS" if passed else "WARN",
            category="endpoint",
            detail=f"Response time: {resp.response_time_ms}ms (threshold: {MAX_RESPONSE_TIME_MS}ms)",
            metric=f"{resp.response_time_ms}ms",
            severity="medium" if not passed else "low",
        ))
        assert passed, f"Response time {resp.response_time_ms}ms exceeded {MAX_RESPONSE_TIME_MS}ms"

    def test_posts_returns_list(self):
        resp = client.get(ENDPOINTS["posts"])
        passed = isinstance(resp.data, list) and len(resp.data) > 0
        ResultStore.add(TestResult(
            test_name="posts_returns_nonempty_list",
            endpoint="/posts",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Expected non-empty list, got {type(resp.data).__name__} with {resp.record_count} records",
            severity="critical" if not passed else "low",
        ))
        assert passed

    def test_posts_schema_valid(self):
        resp = client.get(ENDPOINTS["posts"])
        assert resp.ok and isinstance(resp.data, list)
        valid_count, errors = validate_list(Post, resp.data)
        passed = len(errors) == 0
        ResultStore.add(TestResult(
            test_name="posts_schema_validation",
            endpoint="/posts",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"{valid_count}/{len(resp.data)} records passed schema validation. Errors: {errors[:3]}",
            severity="high" if not passed else "low",
        ))
        assert passed, f"Schema errors: {errors[:3]}"

    def test_post_by_id(self):
        resp = client.get_by_id(ENDPOINTS["posts"], 1)
        passed = resp.status_code == 200 and isinstance(resp.data, dict)
        ResultStore.add(TestResult(
            test_name="post_by_id_returns_correct_record",
            endpoint="/posts/1",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"GET /posts/1 → {resp.status_code}, id in response: {resp.data.get('id') if resp.data else 'N/A'}",
            severity="high" if not passed else "low",
        ))
        assert passed
        assert resp.data.get("id") == 1

    def test_post_nonexistent_id_returns_404(self):
        resp = client.get_by_id(ENDPOINTS["posts"], 99999)
        passed = resp.status_code == 404
        ResultStore.add(TestResult(
            test_name="posts_404_for_missing_id",
            endpoint="/posts/99999",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Expected 404 for non-existent ID, got {resp.status_code}",
            severity="medium" if not passed else "low",
        ))
        assert passed, f"Expected 404, got {resp.status_code}"

    def test_posts_filtered_by_user(self):
        resp = client.get_filtered(ENDPOINTS["posts"], userId=1)
        passed = resp.ok and all(p.get("userId") == 1 for p in (resp.data or []))
        ResultStore.add(TestResult(
            test_name="posts_filter_by_userId",
            endpoint="/posts?userId=1",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Filter returned {resp.record_count} posts, all userId==1: {passed}",
            severity="medium" if not passed else "low",
        ))
        assert passed


class TestUsersEndpoint:

    def test_users_returns_200(self):
        resp = client.get(ENDPOINTS["users"])
        passed = resp.status_code == 200
        ResultStore.add(TestResult(
            test_name="users_returns_200",
            endpoint="/users",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Status: {resp.status_code}",
            severity="critical" if not passed else "low",
        ))
        assert passed

    def test_users_schema_valid(self):
        resp = client.get(ENDPOINTS["users"])
        assert resp.ok
        valid_count, errors = validate_list(User, resp.data)
        passed = len(errors) == 0
        ResultStore.add(TestResult(
            test_name="users_schema_validation",
            endpoint="/users",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"{valid_count}/{len(resp.data)} valid. Errors: {errors[:2]}",
            severity="high" if not passed else "low",
        ))
        assert passed, f"Schema errors: {errors[:2]}"

    def test_users_emails_unique(self):
        resp = client.get(ENDPOINTS["users"])
        assert resp.ok
        emails = [u.get("email") for u in resp.data]
        dupes  = [e for e in emails if emails.count(e) > 1]
        passed = len(dupes) == 0
        ResultStore.add(TestResult(
            test_name="users_email_uniqueness",
            endpoint="/users",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Duplicate emails found: {dupes}" if dupes else "All emails unique",
            severity="critical" if not passed else "low",
        ))
        assert passed, f"Duplicate emails: {dupes}"


class TestCommentsEndpoint:

    def test_comments_returns_200(self):
        resp = client.get(ENDPOINTS["comments"])
        passed = resp.status_code == 200
        ResultStore.add(TestResult(
            test_name="comments_returns_200",
            endpoint="/comments",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Status: {resp.status_code}",
            severity="critical" if not passed else "low",
        ))
        assert passed

    def test_comments_schema_valid(self):
        resp = client.get(ENDPOINTS["comments"])
        assert resp.ok
        valid_count, errors = validate_list(Comment, resp.data)
        passed = len(errors) == 0
        ResultStore.add(TestResult(
            test_name="comments_schema_validation",
            endpoint="/comments",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"{valid_count}/{len(resp.data)} valid. Errors: {errors[:2]}",
            severity="high" if not passed else "low",
        ))
        assert passed, f"Schema errors: {errors[:2]}"

    def test_comments_filtered_by_post(self):
        resp = client.get_filtered(ENDPOINTS["comments"], postId=1)
        passed = resp.ok and all(c.get("postId") == 1 for c in (resp.data or []))
        ResultStore.add(TestResult(
            test_name="comments_filter_by_postId",
            endpoint="/comments?postId=1",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"{resp.record_count} comments returned, all postId==1: {passed}",
            severity="medium" if not passed else "low",
        ))
        assert passed


class TestTodosEndpoint:

    def test_todos_returns_200(self):
        resp = client.get(ENDPOINTS["todos"])
        passed = resp.status_code == 200
        ResultStore.add(TestResult(
            test_name="todos_returns_200",
            endpoint="/todos",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"Status: {resp.status_code}",
            severity="critical" if not passed else "low",
        ))
        assert passed

    def test_todos_schema_valid(self):
        resp = client.get(ENDPOINTS["todos"])
        assert resp.ok
        valid_count, errors = validate_list(Todo, resp.data)
        passed = len(errors) == 0
        ResultStore.add(TestResult(
            test_name="todos_schema_validation",
            endpoint="/todos",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"{valid_count}/{len(resp.data)} valid",
            severity="high" if not passed else "low",
        ))
        assert passed, f"Errors: {errors[:2]}"

    def test_todos_filtered_by_completion(self):
        resp = client.get_filtered(ENDPOINTS["todos"], completed=True)
        passed = resp.ok and all(t.get("completed") is True for t in (resp.data or []))
        ResultStore.add(TestResult(
            test_name="todos_filter_completed_true",
            endpoint="/todos?completed=true",
            status="PASS" if passed else "FAIL",
            category="endpoint",
            detail=f"{resp.record_count} todos returned, all completed==True: {passed}",
            severity="medium" if not passed else "low",
        ))
        assert passed

# conftest.py
# pytest fixtures and hooks — runs before/after the full test suite

import logging
import os
import pytest
from utils.result_store import ResultStore
from config.settings import REPORTS_DIR

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
)


def pytest_sessionstart(session):
    """Clear result store at the start of each test run."""
    ResultStore.reset()
    os.makedirs(REPORTS_DIR, exist_ok=True)


def pytest_sessionfinish(session, exitstatus):
    """Save results and generate reports after all tests complete."""
    if not ResultStore.all():
        return

    ResultStore.save()

    summary = ResultStore.summary()
    print(f"\n{'='*55}")
    print(f"  Test Suite Complete")
    print(f"  {summary['total']} tests | {summary['passed']} passed | "
          f"{summary['failed']} failed | {summary['warnings']} warnings")
    print(f"  Pass rate: {summary['pass_rate_pct']}%")
    print(f"  Results saved to: reports/test_results.json")
    print(f"{'='*55}")

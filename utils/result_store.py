# utils/result_store.py
# Collects test results across the full suite run
# Used by reporters to generate final HTML and LLM reports

import json
import os
from dataclasses import dataclass, field
from datetime import datetime

from config.settings import JSON_RESULTS, REPORTS_DIR


@dataclass
class TestResult:
    test_name:   str
    endpoint:    str
    status:      str          # "PASS" | "FAIL" | "WARN"
    category:    str          # "endpoint" | "data_quality" | "contract"
    detail:      str          # human-readable description
    metric:      str = ""     # e.g. "response_time_ms: 345"
    severity:    str = "low"  # "critical" | "high" | "medium" | "low"


class ResultStore:
    """Singleton-style store for test results across the full pytest run."""

    _results: list[TestResult] = []

    @classmethod
    def add(cls, result: TestResult):
        cls._results.append(result)

    @classmethod
    def all(cls) -> list[TestResult]:
        return cls._results

    @classmethod
    def failures(cls) -> list[TestResult]:
        return [r for r in cls._results if r.status == "FAIL"]

    @classmethod
    def warnings(cls) -> list[TestResult]:
        return [r for r in cls._results if r.status == "WARN"]

    @classmethod
    def passes(cls) -> list[TestResult]:
        return [r for r in cls._results if r.status == "PASS"]

    @classmethod
    def summary(cls) -> dict:
        return {
            "run_timestamp":  datetime.utcnow().isoformat(),
            "total":          len(cls._results),
            "passed":         len(cls.passes()),
            "failed":         len(cls.failures()),
            "warnings":       len(cls.warnings()),
            "pass_rate_pct":  round(
                100 * len(cls.passes()) / max(len(cls._results), 1), 1
            ),
        }

    @classmethod
    def to_json_for_llm(cls) -> str:
        """
        Returns a compact JSON string of failures + warnings
        suitable for sending to an LLM.
        """
        issues = cls.failures() + cls.warnings()
        payload = {
            "summary": cls.summary(),
            "issues": [
                {
                    "test":     r.test_name,
                    "endpoint": r.endpoint,
                    "status":   r.status,
                    "category": r.category,
                    "detail":   r.detail,
                    "metric":   r.metric,
                    "severity": r.severity,
                }
                for r in issues
            ],
            "passing_checks": [r.test_name for r in cls.passes()],
        }
        return json.dumps(payload, indent=2)

    @classmethod
    def save(cls):
        """Persists full results to JSON for audit trail."""
        os.makedirs(REPORTS_DIR, exist_ok=True)
        with open(JSON_RESULTS, "w") as f:
            json.dump(
                {
                    "summary": cls.summary(),
                    "results": [
                        {
                            "test_name": r.test_name,
                            "endpoint":  r.endpoint,
                            "status":    r.status,
                            "category":  r.category,
                            "detail":    r.detail,
                            "metric":    r.metric,
                            "severity":  r.severity,
                        }
                        for r in cls._results
                    ],
                },
                f, indent=2
            )

    @classmethod
    def reset(cls):
        cls._results = []

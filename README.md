# API + Data Pipeline Testing Suite with LLM Validation

A production-style QA framework that tests REST API endpoints, validates data quality at the pipeline level, and uses an LLM to automatically generate plain-English defect reports — the kind of report a QA engineer would hand to a product manager.

> **The problem this solves:** Most API test suites tell you *that* something failed. This one tells you *why* it matters, what pattern the failures follow, and what the engineering team should fix first.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      TARGET APIs                                │
│   JSONPlaceholder (posts, users, comments, todos, albums)       │
│   Free REST API — realistic relational data structure           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    TEST LAYER (pytest)                          │
│                                                                 │
│  tests/test_endpoints.py     — status codes, response time,    │
│                                schema validation, edge cases    │
│  tests/test_data_quality.py  — null checks, type checks,       │
│                                referential integrity, ranges    │
│  tests/test_contracts.py     — API contract validation          │
│                                (field names, types, structure)  │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  VALIDATION LAYER                               │
│                                                                 │
│  validators/schema_validator.py   — Pydantic models per        │
│                                     endpoint response           │
│  validators/quality_checks.py    — null rates, type drift,     │
│                                     referential integrity       │
│  validators/contract_validator.py — field presence, types,     │
│                                     value constraints           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   LLM REPORT LAYER                              │
│                                                                 │
│  reporters/llm_reporter.py   — sends test results to           │
│                                 Claude / OpenAI, gets back      │
│                                 plain-English defect report     │
│  reporters/html_reporter.py  — generates visual HTML report     │
│                                 with pass/fail dashboard        │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                     OUTPUTS                                     │
│                                                                 │
│  reports/test_results.json   — raw machine-readable results     │
│  reports/quality_report.html — visual dashboard                 │
│  reports/llm_analysis.md     — AI-generated defect analysis     │
└─────────────────────────────────────────────────────────────────┘
```

---

## What Makes This Different From a Typical QA Portfolio

Most QA portfolios show: "I wrote Selenium tests that click buttons."

This project shows:

| Skill | Where demonstrated |
|---|---|
| API contract testing | `tests/test_contracts.py` — validates field names, types, and structure |
| Data quality validation | `validators/quality_checks.py` — null rates, type drift, referential integrity |
| Schema validation with Pydantic | `validators/schema_validator.py` — typed models per endpoint |
| LLM integration | `reporters/llm_reporter.py` — AI-generated defect analysis |
| CI/CD integration | `.github/workflows/test.yml` — runs on every push |
| Structured test reporting | `reporters/html_reporter.py` — visual HTML dashboard |
| Pipeline thinking | Data flows through validation layers before reaching the report |
| Defect triage instinct | LLM prompt engineered to prioritise issues by business impact |

---

## Project Structure

```
api-pipeline-testing-suite/
│
├── tests/
│   ├── test_endpoints.py       # HTTP status, response time, schema
│   ├── test_data_quality.py    # Null checks, type checks, integrity
│   └── test_contracts.py       # API contract validation
│
├── validators/
│   ├── schema_validator.py     # Pydantic models for each endpoint
│   ├── quality_checks.py       # Data quality rules
│   └── contract_validator.py   # Contract rules engine
│
├── reporters/
│   ├── llm_reporter.py         # LLM-powered defect analysis
│   └── html_reporter.py        # HTML report generator
│
├── utils/
│   ├── api_client.py           # HTTP client with retry + logging
│   └── result_store.py         # Stores test results for reporting
│
├── config/
│   └── settings.py             # API base URLs, thresholds, LLM config
│
├── reports/                    # Generated reports (gitignored)
├── .github/workflows/
│   └── test.yml                # CI/CD pipeline
├── conftest.py                 # pytest fixtures
├── run_suite.py                # One-command full suite runner
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Quickstart

```bash
git clone https://github.com/Aaditya0212/api-pipeline-testing-suite.git
cd api-pipeline-testing-suite
pip install -r requirements.txt

# Run tests only (no LLM needed)
pytest tests/ -v --html=reports/quality_report.html

# Run full suite with LLM report (requires OPENAI_API_KEY or ANTHROPIC_API_KEY)
cp .env.example .env   # add your key
python run_suite.py
```

---

## Sample LLM Report Output

```
## API Quality Analysis — JSONPlaceholder Suite
### Run: 2026-03-17 | 47 tests | 44 passed | 3 failed

**Critical Issues (fix before release):**
The /comments endpoint returns null email fields in approximately 2.1% of
records. Since email is a required field per the API contract, downstream
systems that rely on email for notification routing will silently fail for
those records. Recommend: add a non-null constraint at the database layer
and return a 422 if email is missing on write.

**Warning Issues (fix in next sprint):**
Response time for /posts exceeded the 500ms SLA threshold in 3 of 10 test
runs. This is consistent with a cold-start pattern, suggesting the API
server is not keeping connections warm. Not critical but will affect
perceived performance for first-time users.

**Passed:**
All referential integrity checks passed — every comment's postId maps to a
valid post, and every album's userId maps to a valid user. Schema contracts
for /users, /todos, and /albums all validated successfully.
```

---

## Tech Stack

`Python 3.11` · `pytest` · `requests` · `Pydantic` · `LangChain` · `OpenAI / Anthropic API` · `pytest-html` · `GitHub Actions`

---

**Author:** Aaditya Patel | [LinkedIn](https://linkedin.com/in/aaditya0212) | [GitHub](https://github.com/Aaditya0212)

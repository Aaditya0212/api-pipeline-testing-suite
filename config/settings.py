# config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

# ── API Config ─────────────────────────────────────────────────
BASE_URL = "https://jsonplaceholder.typicode.com"

ENDPOINTS = {
    "posts":    f"{BASE_URL}/posts",
    "users":    f"{BASE_URL}/users",
    "comments": f"{BASE_URL}/comments",
    "todos":    f"{BASE_URL}/todos",
    "albums":   f"{BASE_URL}/albums",
}

# ── Quality Thresholds ─────────────────────────────────────────
MAX_RESPONSE_TIME_MS   = 2000    # fail if response takes longer than this
MAX_NULL_RATE_PCT      = 1.0     # fail if >1% of required fields are null
MIN_RECORD_COUNT       = 1       # fail if endpoint returns fewer records
MAX_FIELD_TYPE_DRIFT   = 0       # fail if any field changes type across records

# ── LLM Config ────────────────────────────────────────────────
LLM_PROVIDER    = os.getenv("LLM_PROVIDER", "anthropic")  # "anthropic" or "openai"
ANTHROPIC_KEY   = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_KEY      = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL_ANTHROPIC = "claude-haiku-4-5-20251001"
LLM_MODEL_OPENAI    = "gpt-4o-mini"
LLM_MAX_TOKENS  = 1000

# ── Reporting ─────────────────────────────────────────────────
REPORTS_DIR     = "reports"
HTML_REPORT     = f"{REPORTS_DIR}/quality_report.html"
JSON_RESULTS    = f"{REPORTS_DIR}/test_results.json"
LLM_REPORT      = f"{REPORTS_DIR}/llm_analysis.md"

# ── HTTP Client ───────────────────────────────────────────────
REQUEST_TIMEOUT  = 10    # seconds
MAX_RETRIES      = 3
RETRY_BACKOFF    = 1.5   # exponential backoff multiplier

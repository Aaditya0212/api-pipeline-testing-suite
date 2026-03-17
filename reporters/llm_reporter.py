# reporters/llm_reporter.py
# The standout feature of this project.
# Sends test results to an LLM and gets back a plain-English
# defect report — the kind a QA lead would hand to a product manager.
# Works with both Anthropic Claude and OpenAI.

import logging
import os
from datetime import datetime

import requests

from config.settings import (
    LLM_PROVIDER, ANTHROPIC_KEY, OPENAI_KEY,
    LLM_MODEL_ANTHROPIC, LLM_MODEL_OPENAI,
    LLM_MAX_TOKENS, LLM_REPORT, REPORTS_DIR
)
from utils.result_store import ResultStore

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a senior QA engineer writing a defect analysis report.
You receive structured test results from an automated API testing suite.
Your job is to write a clear, plain-English report that a product manager or
engineering lead can understand and act on.

Rules:
- Lead with the most critical issues
- Explain WHY each issue matters to the business, not just what failed
- Be specific: mention field names, endpoints, and counts
- Group related issues together
- End with a clear "Recommended Actions" section prioritised by severity
- Write like a human QA professional, not a robot
- Keep it concise — one paragraph per issue group, no bullet point walls
- If all tests passed, acknowledge it and note what was validated
"""

ANALYSIS_PROMPT_TEMPLATE = """Here are the results from an automated API and data quality test suite
run against the JSONPlaceholder REST API. This suite covers 5 endpoints:
/posts, /users, /comments, /todos, /albums.

Test Results:
{results_json}

Please write a QA defect analysis report in plain English. Structure it as:
1. Executive Summary (2-3 sentences)
2. Critical Issues (if any — things that need fixing before release)
3. Warning Issues (if any — things to fix in the next sprint)
4. What Passed (brief summary of validated areas)
5. Recommended Actions (prioritised list)

Keep the whole report under 500 words. Write it as if you're a senior QA engineer
briefing a product team who are about to make a release decision."""


def _call_anthropic(prompt: str) -> str:
    """Calls Anthropic Claude API directly."""
    if not ANTHROPIC_KEY:
        return _no_key_message("ANTHROPIC_API_KEY")

    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key":         ANTHROPIC_KEY,
            "anthropic-version": "2023-06-01",
            "content-type":      "application/json",
        },
        json={
            "model":      LLM_MODEL_ANTHROPIC,
            "max_tokens": LLM_MAX_TOKENS,
            "system":     SYSTEM_PROMPT,
            "messages":   [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["content"][0]["text"]


def _call_openai(prompt: str) -> str:
    """Calls OpenAI API."""
    if not OPENAI_KEY:
        return _no_key_message("OPENAI_API_KEY")

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENAI_KEY}",
            "Content-Type":  "application/json",
        },
        json={
            "model":      LLM_MODEL_OPENAI,
            "max_tokens": LLM_MAX_TOKENS,
            "messages": [
                {"role": "system",  "content": SYSTEM_PROMPT},
                {"role": "user",    "content": prompt},
            ],
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def _no_key_message(key_name: str) -> str:
    return (
        f"## LLM Analysis Unavailable\n\n"
        f"No `{key_name}` found in environment. "
        f"Set it in your `.env` file to enable AI-generated reports.\n\n"
        f"Run `pytest tests/ -v` for full test results without LLM analysis."
    )


def generate_report() -> str:
    """
    Sends test results to an LLM and returns a plain-English report.
    Falls back gracefully if no API key is set.
    """
    results_json = ResultStore.to_json_for_llm()
    prompt       = ANALYSIS_PROMPT_TEMPLATE.format(results_json=results_json)
    summary      = ResultStore.summary()

    logger.info(
        f"Sending {summary['total']} test results to LLM "
        f"({summary['failed']} failures, {summary['warnings']} warnings)"
    )

    try:
        if LLM_PROVIDER == "anthropic":
            analysis = _call_anthropic(prompt)
        else:
            analysis = _call_openai(prompt)

        logger.info("LLM analysis generated successfully")

    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        analysis = (
            f"## LLM Analysis Failed\n\nError: {e}\n\n"
            f"Raw results available in `reports/test_results.json`."
        )

    report = f"""# API Quality Analysis — LLM Report
**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}
**Provider:** {LLM_PROVIDER.title()}
**Suite Summary:** {summary['total']} tests · {summary['passed']} passed · {summary['failed']} failed · {summary['warnings']} warnings

---

{analysis}

---
*Generated automatically by api-pipeline-testing-suite*
*Raw results: reports/test_results.json*
"""

    os.makedirs(REPORTS_DIR, exist_ok=True)
    with open(LLM_REPORT, "w") as f:
        f.write(report)

    logger.info(f"LLM report saved to {LLM_REPORT}")
    return report

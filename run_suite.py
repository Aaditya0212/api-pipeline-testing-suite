# run_suite.py
# One-command runner: runs all tests, generates HTML report, generates LLM report
# Usage: python run_suite.py

import logging
import os
import subprocess
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting full API testing suite...")

    # Run pytest
    result = subprocess.run(
        [
            sys.executable, "-m", "pytest",
            "tests/",
            "-v",
            "--tb=short",
            "--no-header",
        ],
        capture_output=False,
    )

    # Generate HTML report
    logger.info("Generating HTML report...")
    from reporters.html_reporter import generate_html_report
    html_path = generate_html_report()
    logger.info(f"HTML report → {html_path}")

    # Generate LLM report
    logger.info("Generating LLM analysis report...")
    from reporters.llm_reporter import generate_report
    llm_report = generate_report()
    print("\n" + "="*60)
    print("  LLM ANALYSIS")
    print("="*60)
    print(llm_report)

    logger.info("Suite complete. Check the reports/ directory.")
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()

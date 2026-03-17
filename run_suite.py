import json
import logging
import os
import subprocess
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
logger = logging.getLogger(__name__)

def load_results_from_json():
    from utils.result_store import ResultStore, TestResult
    json_path = "reports/test_results.json"
    if not os.path.exists(json_path):
        return
    with open(json_path) as f:
        data = json.load(f)
    ResultStore.reset()
    for r in data.get("results", []):
        ResultStore.add(TestResult(
            test_name=r["test_name"], endpoint=r["endpoint"],
            status=r["status"], category=r["category"],
            detail=r["detail"], metric=r.get("metric", ""),
            severity=r.get("severity", "low"),
        ))
    logger.info(f"Loaded {len(data.get('results', []))} results from JSON")

def main():
    result = subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short", "--no-header"], capture_output=False)
    load_results_from_json()
    from reporters.html_reporter import generate_html_report
    generate_html_report()
    logger.info("Done! Open reports/quality_report.html in your browser.")
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()
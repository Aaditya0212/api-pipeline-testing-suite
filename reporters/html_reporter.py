# reporters/html_reporter.py
# Generates a clean visual HTML report from test results
# No external libraries needed — pure Python string generation

import os
from datetime import datetime
from utils.result_store import ResultStore
from config.settings import HTML_REPORT, REPORTS_DIR


def generate_html_report() -> str:
    """Generates an HTML dashboard from ResultStore and saves it."""
    results  = ResultStore.all()
    summary  = ResultStore.summary()
    failures = ResultStore.failures()
    warnings = ResultStore.warnings()
    passes   = ResultStore.passes()

    pass_rate_color = (
        "#27500A" if summary["pass_rate_pct"] >= 90 else
        "#854F0B" if summary["pass_rate_pct"] >= 70 else
        "#A32D2D"
    )

    def badge(status: str) -> str:
        colors = {
            "PASS": ("background:#EAF3DE;color:#27500A", "PASS"),
            "FAIL": ("background:#FCEBEB;color:#A32D2D", "FAIL"),
            "WARN": ("background:#FAEEDA;color:#854F0B", "WARN"),
        }
        style, label = colors.get(status, ("background:#F1EFE8;color:#5F5E5A", status))
        return f'<span style="padding:2px 8px;border-radius:20px;font-size:11px;font-weight:500;{style}">{label}</span>'

    def severity_badge(severity: str) -> str:
        colors = {
            "critical": "background:#FCEBEB;color:#A32D2D",
            "high":     "background:#FAEEDA;color:#854F0B",
            "medium":   "background:#E6F1FB;color:#185FA5",
            "low":      "background:#EAF3DE;color:#27500A",
        }
        style = colors.get(severity, "background:#F1EFE8;color:#5F5E5A")
        return f'<span style="padding:2px 8px;border-radius:20px;font-size:10px;font-weight:500;{style}">{severity}</span>'

    rows = "\n".join(
        f"""<tr>
            <td style="padding:10px 12px;font-size:13px;color:#3d3d3a">{r.test_name}</td>
            <td style="padding:10px 12px;font-size:12px;color:#73726c;font-family:monospace">{r.endpoint}</td>
            <td style="padding:10px 12px">{badge(r.status)}</td>
            <td style="padding:10px 12px;font-size:11px;text-transform:uppercase;color:#888">{r.category}</td>
            <td style="padding:10px 12px;font-size:13px;color:#3d3d3a">{r.detail[:120]}{'...' if len(r.detail) > 120 else ''}</td>
            <td style="padding:10px 12px">{severity_badge(r.severity)}</td>
        </tr>"""
        for r in results
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>API Quality Report — {summary['run_timestamp'][:10]}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f8f7f4; color: #2c2c2a; padding: 32px; }}
    .header {{ margin-bottom: 28px; }}
    .header h1 {{ font-size: 22px; font-weight: 500; color: #2c2c2a; margin-bottom: 4px; }}
    .header p {{ font-size: 13px; color: #73726c; }}
    .cards {{ display: flex; gap: 16px; margin-bottom: 28px; flex-wrap: wrap; }}
    .card {{ background: white; border: 1px solid #e5e3dc; border-radius: 12px; padding: 20px 24px; min-width: 140px; }}
    .card-value {{ font-size: 32px; font-weight: 500; line-height: 1; }}
    .card-label {{ font-size: 12px; color: #73726c; margin-top: 4px; }}
    .table-wrap {{ background: white; border: 1px solid #e5e3dc; border-radius: 12px; overflow: hidden; }}
    .table-header {{ padding: 16px 20px; border-bottom: 1px solid #e5e3dc; font-size: 14px; font-weight: 500; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th {{ padding: 10px 12px; text-align: left; font-size: 11px; font-weight: 500; color: #888; text-transform: uppercase; letter-spacing: 0.05em; border-bottom: 1px solid #e5e3dc; background: #fafaf8; }}
    tr:not(:last-child) td {{ border-bottom: 1px solid #f0ede6; }}
    tr:hover td {{ background: #fafaf8; }}
  </style>
</head>
<body>
  <div class="header">
    <h1>API Quality Report</h1>
    <p>Generated {datetime.utcnow().strftime('%Y-%m-%d at %H:%M UTC')} · JSONPlaceholder API</p>
  </div>

  <div class="cards">
    <div class="card">
      <div class="card-value">{summary['total']}</div>
      <div class="card-label">Total tests</div>
    </div>
    <div class="card">
      <div class="card-value" style="color:#27500A">{summary['passed']}</div>
      <div class="card-label">Passed</div>
    </div>
    <div class="card">
      <div class="card-value" style="color:#A32D2D">{summary['failed']}</div>
      <div class="card-label">Failed</div>
    </div>
    <div class="card">
      <div class="card-value" style="color:#854F0B">{summary['warnings']}</div>
      <div class="card-label">Warnings</div>
    </div>
    <div class="card">
      <div class="card-value" style="color:{pass_rate_color}">{summary['pass_rate_pct']}%</div>
      <div class="card-label">Pass rate</div>
    </div>
  </div>

  <div class="table-wrap">
    <div class="table-header">All Test Results</div>
    <table>
      <thead>
        <tr>
          <th>Test</th>
          <th>Endpoint</th>
          <th>Status</th>
          <th>Category</th>
          <th>Detail</th>
          <th>Severity</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>
  </div>

  <p style="margin-top:20px;font-size:12px;color:#888">
    See reports/llm_analysis.md for AI-generated defect analysis ·
    See reports/test_results.json for raw results
  </p>
</body>
</html>"""

    os.makedirs(REPORTS_DIR, exist_ok=True)
    with open(HTML_REPORT, "w") as f:
        f.write(html)

    return HTML_REPORT

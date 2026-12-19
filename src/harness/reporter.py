"""Latency aggregation, JSON report writing, and terminal summary formatting."""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from harness.models import EvalReport, EvalResult, LatencySummary


def compute_latency_summary(results: Sequence[EvalResult]) -> LatencySummary:
    """Compute min, max, average, and p95 latency in milliseconds."""
    if not results:
        return LatencySummary(min_ms=0.0, max_ms=0.0, avg_ms=0.0, p95_ms=0.0)

    latencies = sorted(result.latency_ms for result in results)
    count = len(latencies)
    p95_index = min(count - 1, max(0, math.ceil(0.95 * count) - 1))

    return LatencySummary(
        min_ms=round(latencies[0], 2),
        max_ms=round(latencies[-1], 2),
        avg_ms=round(sum(latencies) / count, 2),
        p95_ms=round(latencies[p95_index], 2),
    )


def build_report(
    results: Sequence[EvalResult],
    *,
    model: str,
    dataset_names: Sequence[str],
    timestamp: str | None = None,
) -> EvalReport:
    """Build a structured ``EvalReport`` from individual evaluation results."""
    result_list = list(results)
    total_cases = len(result_list)
    passed_cases = sum(1 for result in result_list if result.passed)
    failed_cases = total_cases - passed_cases
    pass_rate = round((passed_cases / total_cases) * 100.0, 2) if total_cases > 0 else 0.0
    report_timestamp = timestamp or datetime.now(UTC).isoformat().replace("+00:00", "Z")

    return EvalReport(
        timestamp=report_timestamp,
        model=model,
        datasets=list(dataset_names),
        total_cases=total_cases,
        passed_cases=passed_cases,
        failed_cases=failed_cases,
        pass_rate=pass_rate,
        latency=compute_latency_summary(result_list),
        results=result_list,
    )


def default_report_path(
    reports_dir: Path | str = "reports",
    *,
    now: datetime | None = None,
) -> Path:
    """Generate a timestamped default JSON report path under ``reports_dir``."""
    ts = (now or datetime.now(UTC)).strftime("%Y%m%dT%H%M%SZ")
    return Path(reports_dir) / f"eval_report_{ts}.json"


def write_json_report(report: EvalReport, output_path: Path | str) -> Path:
    """Serialize an ``EvalReport`` as formatted JSON to ``output_path``."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path


def format_terminal_summary(
    report: EvalReport,
    *,
    report_path: Path | None = None,
) -> str:
    """Format a concise human-readable evaluation summary for terminal output."""
    status_label = "PASS" if report.failed_cases == 0 else "FAIL"
    datasets_str = ", ".join(report.datasets) if report.datasets else "<none>"
    lines: list[str] = [
        f"Harness Evaluation Summary [{status_label}]",
        f"Model:    {report.model}",
        f"Datasets: {datasets_str}",
        (
            f"Results:  {report.passed_cases}/{report.total_cases} passed "
            f"({report.pass_rate:.2f}%), {report.failed_cases} failed"
        ),
        (
            f"Latency:  min={report.latency.min_ms:.2f}ms "
            f"avg={report.latency.avg_ms:.2f}ms "
            f"p95={report.latency.p95_ms:.2f}ms "
            f"max={report.latency.max_ms:.2f}ms"
        ),
    ]

    if report.results:
        lines.append("")
        for result in report.results:
            tag = "PASS" if result.passed else "FAIL"
            lines.append(
                f"  [{tag}] {result.case_id} ({result.evaluator}) - {result.latency_ms:.2f}ms"
            )
            for error in result.errors:
                lines.append(f"         - {error}")

    if report_path is not None:
        lines.append("")
        lines.append(f"Report written to: {report_path}")

    return "\n".join(lines)

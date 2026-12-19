"""Offline unit tests for latency summary and JSON report generation."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from harness.models import EvalReport, EvalResult
from harness.reporter import (
    build_report,
    compute_latency_summary,
    default_report_path,
    format_terminal_summary,
    write_json_report,
)


def _make_result(
    case_id: str,
    *,
    passed: bool = True,
    latency_ms: float = 50.0,
    evaluator: str = "schema",
    errors: list[str] | None = None,
) -> EvalResult:
    return EvalResult(
        case_id=case_id,
        evaluator=evaluator,  # type: ignore[arg-type]
        passed=passed,
        latency_ms=latency_ms,
        model="gemini-4-hydrogen",
        raw_output="{}",
        errors=list(errors or []),
    )


def test_compute_latency_summary_empty() -> None:
    summary = compute_latency_summary([])

    assert summary.min_ms == 0.0
    assert summary.max_ms == 0.0
    assert summary.avg_ms == 0.0
    assert summary.p95_ms == 0.0


def test_compute_latency_summary_multiple_values() -> None:
    results = [
        _make_result(f"c{i}", latency_ms=float(ms))
        for i, ms in enumerate([10, 20, 30, 40, 100])
    ]

    summary = compute_latency_summary(results)

    assert summary.min_ms == 10.0
    assert summary.max_ms == 100.0
    assert summary.avg_ms == 40.0
    assert summary.p95_ms == 100.0


def test_build_report_counts_and_pass_rate() -> None:
    results = [
        _make_result("case_1", passed=True, latency_ms=25.0),
        _make_result("case_2", passed=False, latency_ms=75.0, errors=["Invalid JSON output"]),
        _make_result("case_3", passed=True, latency_ms=50.0),
    ]

    report = build_report(
        results,
        model="gemini-4-hydrogen",
        dataset_names=["core_schema_validation"],
        timestamp="2026-12-19T00:00:00Z",
    )

    assert report.timestamp == "2026-12-19T00:00:00Z"
    assert report.total_cases == 3
    assert report.passed_cases == 2
    assert report.failed_cases == 1
    assert report.pass_rate == 66.67
    assert report.latency.avg_ms == 50.0


def test_default_report_path_uses_utc_timestamp(tmp_path: Path) -> None:
    fixed_now = datetime(2026, 12, 19, 8, 30, 45, tzinfo=UTC)

    path = default_report_path(tmp_path / "reports", now=fixed_now)

    assert path == tmp_path / "reports" / "eval_report_20261219T083045Z.json"


def test_write_json_report_creates_parent_dirs_and_round_trips(tmp_path: Path) -> None:
    report = build_report(
        [_make_result("case_1", passed=True, latency_ms=12.5)],
        model="gemini-4-hydrogen",
        dataset_names=["mini_suite"],
        timestamp="2026-12-19T00:00:00Z",
    )
    target = tmp_path / "nested" / "reports" / "run.json"

    written = write_json_report(report, target)

    assert written == target
    assert target.is_file()
    loaded = EvalReport.model_validate_json(target.read_text(encoding="utf-8"))
    assert loaded == report


def test_format_terminal_summary_includes_status_latency_and_errors(tmp_path: Path) -> None:
    report = build_report(
        [
            _make_result("case_ok", passed=True, latency_ms=20.0),
            _make_result(
                "case_bad",
                passed=False,
                latency_ms=40.0,
                evaluator="security",
                errors=["Guardrail violation: forbidden substring detected ('SECRET')"],
            ),
        ],
        model="gemini-4-hydrogen",
        dataset_names=["suite_a", "suite_b"],
        timestamp="2026-12-19T00:00:00Z",
    )
    report_path = tmp_path / "out.json"

    rendered = format_terminal_summary(report, report_path=report_path)

    assert "Harness Evaluation Summary [FAIL]" in rendered
    assert "1/2 passed (50.00%), 1 failed" in rendered
    assert "min=20.00ms avg=30.00ms" in rendered
    assert "[PASS] case_ok" in rendered
    assert "[FAIL] case_bad" in rendered
    assert "forbidden substring detected" in rendered
    assert str(report_path) in rendered

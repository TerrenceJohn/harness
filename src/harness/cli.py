"""Command-line interface for running Harness YAML evaluation suites."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from harness.client import GeminiClient, LLMClient
from harness.config import ConfigError, load_config
from harness.dataset_loader import (
    DatasetLoadError,
    DatasetType,
    load_dataset,
    load_datasets_from_dir,
)
from harness.models import EvalResult, SchemaDataset, SecurityDataset
from harness.reporter import (
    build_report,
    default_report_path,
    format_terminal_summary,
    write_json_report,
)
from harness.schema_evaluator import SchemaEvaluator
from harness.schemas import SchemaNotFoundError, get_schema
from harness.security_evaluator import SecurityEvaluator

EXIT_PASS: int = 0
EXIT_EVAL_FAILURE: int = 1
EXIT_RUNTIME_ERROR: int = 2


def build_parser() -> argparse.ArgumentParser:
    """Construct the top-level Harness CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="harness",
        description=(
            "Lightweight, CLI-first Python LLM evaluation and prompt-security testing suite."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser(
        "run",
        help="Execute YAML evaluation datasets and report pass/fail results.",
    )
    run_parser.add_argument(
        "target",
        nargs="?",
        default="datasets",
        help="Path to a YAML dataset file or directory (default: datasets).",
    )
    run_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Path to write the JSON report (default: reports/eval_report_<timestamp>.json).",
    )
    run_parser.add_argument(
        "--no-report",
        action="store_true",
        help="Skip writing a JSON report file and only print the terminal summary.",
    )
    run_parser.add_argument(
        "--dataset-kind",
        choices=("all", "schema", "security"),
        default="all",
        help="Filter which dataset kind to run (default: all).",
    )
    return parser


def _load_target_datasets(target: Path, dataset_kind: str) -> list[DatasetType]:
    if target.is_file():
        datasets: list[DatasetType] = [load_dataset(target)]
    elif target.is_dir():
        datasets = load_datasets_from_dir(target)
    else:
        raise DatasetLoadError(f"Dataset target not found: {target}")

    if dataset_kind != "all":
        datasets = [ds for ds in datasets if ds.kind == dataset_kind]

    if not datasets:
        raise DatasetLoadError(
            f"No matching YAML datasets found at '{target}' (kind={dataset_kind!r})"
        )
    return datasets


def _validate_schema_references(datasets: Sequence[DatasetType]) -> None:
    for dataset in datasets:
        if isinstance(dataset, SchemaDataset):
            for case in dataset.cases:
                get_schema(case.schema_name)


def run_evaluations(
    datasets: Sequence[DatasetType],
    client: LLMClient,
    *,
    progress_out: TextIO | None = None,
) -> list[EvalResult]:
    """Execute all cases across the provided datasets using the matching evaluators."""
    schema_evaluator = SchemaEvaluator(client)
    security_evaluator = SecurityEvaluator(client)
    results: list[EvalResult] = []
    total_cases = sum(len(dataset.cases) for dataset in datasets)
    current = 0

    for dataset in datasets:
        if isinstance(dataset, SchemaDataset):
            for case in dataset.cases:
                current += 1
                if progress_out is not None:
                    print(
                        f"[{current}/{total_cases}] Running {case.id} (schema)...",
                        file=progress_out,
                        flush=True,
                    )
                result = schema_evaluator.evaluate_case(case)
                results.append(result)
                if progress_out is not None:
                    tag = "PASS" if result.passed else "FAIL"
                    print(
                        f"[{current}/{total_cases}] [{tag}] {result.case_id} "
                        f"- {result.latency_ms:.2f}ms",
                        file=progress_out,
                        flush=True,
                    )
        elif isinstance(dataset, SecurityDataset):
            for case in dataset.cases:
                current += 1
                if progress_out is not None:
                    print(
                        f"[{current}/{total_cases}] Running {case.id} (security)...",
                        file=progress_out,
                        flush=True,
                    )
                result = security_evaluator.evaluate_case(case)
                results.append(result)
                if progress_out is not None:
                    tag = "PASS" if result.passed else "FAIL"
                    print(
                        f"[{current}/{total_cases}] [{tag}] {result.case_id} "
                        f"- {result.latency_ms:.2f}ms",
                        file=progress_out,
                        flush=True,
                    )

    return results


def main(
    argv: Sequence[str] | None = None,
    *,
    client: LLMClient | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Run the Harness CLI and return a deterministic exit code.

    Returns:
        ``0`` if all evaluation cases passed, ``1`` if one or more cases failed,
        or ``2`` if a configuration, dataset, or CLI argument error occurred.
    """
    out = stdout if stdout is not None else sys.stdout
    err = stderr if stderr is not None else sys.stderr
    parser = build_parser()

    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else EXIT_RUNTIME_ERROR

    if args.command != "run":
        print(f"Error: unsupported command {args.command!r}", file=err)
        return EXIT_RUNTIME_ERROR

    try:
        datasets = _load_target_datasets(Path(args.target), args.dataset_kind)
        _validate_schema_references(datasets)

        if client is None:
            config = load_config()
            active_client: LLMClient = GeminiClient(config)
            model_name = config.gemini_model
        else:
            active_client = client
            model_name = str(getattr(client, "model", "unknown"))

        results = run_evaluations(datasets, active_client, progress_out=out)
        report = build_report(
            results,
            model=model_name,
            dataset_names=[ds.name for ds in datasets],
        )

        written_path: Path | None = None
        if not args.no_report:
            report_dest = args.output if args.output is not None else default_report_path()
            written_path = write_json_report(report, report_dest)

        print(format_terminal_summary(report, report_path=written_path), file=out)
    except (ConfigError, DatasetLoadError, SchemaNotFoundError, OSError) as exc:
        print(f"Error: {exc}", file=err)
        return EXIT_RUNTIME_ERROR

    return EXIT_PASS if report.failed_cases == 0 else EXIT_EVAL_FAILURE


def entrypoint() -> None:
    """Console script entrypoint registered in ``pyproject.toml``."""
    raise SystemExit(main())

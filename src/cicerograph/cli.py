"""Command-line interface for cicerograph (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .advisor import (
    analyze_folded_stacks,
    audit_profile_bundle,
    diff_flamegraphs,
    narrate_optimization_brief,
    run_doctor,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends, ping_raw


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cicerograph",
        description="Folded flamegraph analyzer, Amdahl's Law speedup calculator, and regression differ.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_an = sub.add_parser("analyze", help="Analyze a folded flamegraph file")
    p_an.add_argument("input_folded", type=Path)
    p_an.add_argument("--target", default="")
    p_an.add_argument("--factor", type=float, default=10.0)
    p_an.add_argument("--top-n", type=int, default=10)
    p_an.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_diff = sub.add_parser("diff", help="Diff baseline and current folded flamegraphs")
    p_diff.add_argument("baseline_folded", type=Path)
    p_diff.add_argument("current_folded", type=Path)
    p_diff.add_argument("--threshold-pct", type=float, default=5.0)
    p_diff.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_nar = sub.add_parser(
        "narrate", help="Narrate an executive bottleneck brief from a folded file"
    )
    p_nar.add_argument("input_folded", type=Path)
    p_nar.add_argument("--factor", type=float, default=10.0)
    p_nar.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_aud = sub.add_parser(
        "audit-bundle", help="Run full analysis, diff, and narration on a JSON bundle"
    )
    p_aud.add_argument("input_json", type=Path)
    p_aud.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    sub.add_parser("doctor", help="Check Rust worker availability and Rust/Python parity")

    p_ping = sub.add_parser("ping", help="Ping the active backend")
    p_ping.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or commercial license token"
    )
    p_lic.add_argument("--token", default=None)

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)

    if args.command == "analyze":
        txt = args.input_folded.read_text(encoding="utf-8")
        _emit(
            analyze_folded_stacks(
                txt,
                target_func=args.target,
                optimization_factor=args.factor,
                top_n=args.top_n,
                backend=args.backend,
            )
        )
        return 0
    if args.command == "diff":
        b_txt = args.baseline_folded.read_text(encoding="utf-8")
        c_txt = args.current_folded.read_text(encoding="utf-8")
        _emit(
            diff_flamegraphs(
                b_txt,
                c_txt,
                regression_threshold_pct=args.threshold_pct,
                backend=args.backend,
            )
        )
        return 0
    if args.command == "narrate":
        txt = args.input_folded.read_text(encoding="utf-8")
        analysis = analyze_folded_stacks(txt, optimization_factor=args.factor, backend=args.backend)
        _emit(narrate_optimization_brief(analysis))
        return 0
    if args.command == "audit-bundle":
        payload = _read_json_input(args.input_json)
        _emit(audit_profile_bundle(payload, backend=args.backend))
        return 0
    if args.command == "doctor":
        _emit(run_doctor())
        return 0
    if args.command == "ping":
        _emit(ping_raw(backend=args.backend))
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token))
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

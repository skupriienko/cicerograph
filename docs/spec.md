# cicerograph Technical Specification

## Overview

`cicerograph` is a zero-dependency folded flamegraph analyzer, Amdahl's Law speedup calculator, regression differ, and deterministic executive bottleneck narrator backed by a `#![forbid(unsafe_code)]` Pure Safe Rust stdio worker (`cicerograph-worker`) with exact pure-Python fallback parity.

## Architecture

- **Python Public API (`src/cicerograph/advisor.py`, `models.py`, `__init__.py`)**:
  - `analyze_folded_stacks(folded_text, *, target_func="", optimization_factor=10.0, top_n=10, backend="auto")`: Parses semicolon-delimited folded stacks, computes self and inclusive sample counts and percentages, detects direct/indirect recursion loops, and calculates Amdahl's Law maximum system speedup for `target_func` (or the top self-time hotspot).
  - `diff_flamegraphs(baseline_folded, current_folded, *, regression_threshold_pct=5.0, backend="auto")`: Compares baseline and current folded profiles, reporting regressions (`delta_pct >= regression_threshold_pct`) and improvements.
  - `narrate_optimization_brief(analysis, diff=None)`: Formats a deterministic Markdown executive bottleneck brief (`headline`, `amdahl_summary`, `recursion_warning`, `regression_summary`, `brief_markdown`).
  - `audit_profile_bundle(bundle, *, backend="auto")`: Runs analysis, optional baseline diff, and narration in a single call.
  - `run_doctor()`: Verifies Rust worker availability (`using_rust_backend()`) and Rust/Python output parity.
  - `FlameHotspot`: Frozen dataclass representing a function's self/inclusive samples and percentages.
- **Rust Core & Parity Fallback (`rust/src/lib.rs`, `rust/src/main.rs`, `src/cicerograph/rust_core/`)**:
  - `cicerograph_core` (`rlib`) and `cicerograph-worker` (`bin`) compiled with `#![forbid(unsafe_code)]` and zero third-party Rust crates.
  - `worker.py` communicates over line-delimited JSON stdio (`--worker`) with thread-safe process reuse and clean `weakref.finalize` / `atexit` termination.
  - `CICEROGRAPH_DISABLE_RUST=1` forces pure-Python fallback (`fallback.py`).
- **CLI (`src/cicerograph/cli.py`)**:
  - Entrypoint `cicerograph` with 9 subcommands: `analyze`, `diff`, `narrate`, `audit-bundle`, `doctor`, `ping`, `verify-license`, `benchmark`, `mcp`.
- **MCP Server (`src/cicerograph/mcp_server.py`)**:
  - Entrypoint `cicerograph-mcp` implementing stdio JSON-RPC 2.0 (`protocolVersion: "2026-07-28"`) with 4 MiB line cap (`MAX_STDIN_LINE_BYTES = 4_194_304`) and 8 tools: `cicerograph_analyze_stacks`, `cicerograph_diff_flamegraphs`, `cicerograph_narrate_brief`, `cicerograph_audit_bundle`, `cicerograph_doctor`, `cicerograph_ping`, `cicerograph_verify_license`, `cicerograph_benchmark`.
- **License Guard (`src/cicerograph/license_guard.py`)**:
  - HMAC-SHA256 offline token verification (`cicerograph_offline_<org>_<tier>_<sig>`) and Community Seed default when `CICEROGRAPH_ENFORCE_LICENSE=0`.

## Non-Goals

- Live kernel/eBPF/DTrace/perf sampling or symbolization (expects already-folded stack text).
- Interactive SVG/HTML flamegraph rendering.
- Dynamic call-graph or heap-allocation timeline profiling.

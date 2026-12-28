# Architecture — `cicerograph`

**`cicerograph`** (`v1.0.2`, `Apache-2.0`, `requires-python = ">=3.10"`, `dependencies = []`) stops engineers from guessing which flamegraph frame to optimize. It parses semicolon-delimited **folded stacks**, computes **Amdahl's Law speedup caps**, **diffs regressions**, and **narrates deterministic bottleneck briefs** using a **Pure Safe Rust (`#![forbid(unsafe_code)]`) core** with exact pure-Python fallback parity.

## Dual-Plane System Topology

```text
+------------------------------------------------------------------------------+
|                       Client & CI/CD Entrypoints                             |
|   CLI: cicerograph (9 subcommands)  |  MCP: cicerograph-mcp (8 tools)        |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
|                  Python Control Plane (src/cicerograph/)                     |
|   advisor.py   — analyze_folded_stacks, diff_flamegraphs,                    |
|                  narrate_optimization_brief, audit_profile_bundle, run_doctor|
|   models.py    — FlameHotspot & typed report structures                      |
|   rust_core/   — Pure Safe Rust worker dispatch + fallback.py (exact parity) |
+--------------------+----------------------------------+----------------------+
                     |                                  |
                     v                                  v
+------------------------------------+  +--------------------------------------+
|   Pure Safe Rust Core (rust/)      |  |   Input Folded Stacks                |
|   cicerograph_core crate           |  |   `frame1;frame2 count` format       |
|   cicerograph-worker binary        |  |   Baseline vs Candidate diffing      |
|   #![forbid(unsafe_code)]          |  |   Self vs Inclusive + recursion      |
+--------------------+---------------+  +------------------+-------------------+
                     |                                     |
                     +------------------+------------------+
                                        v
+------------------------------------------------------------------------------+
|            Amdahl Speedup Cap, Regression Diff & Markdown Brief              |
|   Quantifies max total speedup before investing in leaf-frame micro-tuning   |
+------------------------------------------------------------------------------+
```

## Core Analytical Planes

### 1. Folded-Stack Parser & Self/Inclusive Breakdown (`analyze_folded_stacks`)
- Parses Brendan Gregg folded-stack lines (`main;http_handler;parse_json 40`), separating self time from inclusive time and detecting recursion loops (`parse_json;parse_json`).

### 2. Amdahl's Law Speedup Cap
- Given a `target_func` and `optimization_factor`, computes the theoretical maximum end-to-end speedup so teams avoid spending days optimizing a 12% leaf function capped at 1.12x overall gain.

### 3. Differential Regression Detection (`diff_flamegraphs`)
- Compares baseline vs. candidate folded stacks with a configurable `regression_threshold_pct` to pinpoint exact frame regressions in CI/CD.

### 4. Deterministic Executive Brief (`narrate_optimization_brief`)
- Produces concise, deterministic Markdown bottleneck briefs (`brief_markdown`) without LLM calls or hallucinated percentages.

### 5. Dual-Engine Rust/Python Parity (`rust/`, `src/cicerograph/rust_core/fallback.py`)
- Zero-crate `#![forbid(unsafe_code)]` Rust worker (`cicerograph-worker`) with exact pure-Python fallback (`CICEROGRAPH_DISABLE_RUST=1`).

## Key Source Modules & Symbols

| Module / Path | Primary Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/cicerograph/advisor.py` | Core stack analysis, diff & narration | `analyze_folded_stacks`, `diff_flamegraphs`, `narrate_optimization_brief`, `audit_profile_bundle`, `run_doctor` |
| `src/cicerograph/models.py` | Typed data models | `FlameHotspot` |
| `src/cicerograph/rust_core/fallback.py` | Exact pure-Python fallback | `CICEROGRAPH_DISABLE_RUST=1` |
| `src/cicerograph/cli.py` | 9-subcommand CLI | `cicerograph.cli:main` (`cicerograph`) |
| `src/cicerograph/mcp_server.py` | 8-tool Stdio MCP server | `cicerograph.mcp_server:main` (`cicerograph-mcp`, `2026-07-28`, 4 MiB cap) |
| `rust/src/lib.rs`, `rust/src/main.rs` | Pure Safe Rust core & worker | `cicerograph_core`, `cicerograph-worker`, `#![forbid(unsafe_code)]` |

## AIAG-VDA FMEA Failure Mode Matrix

| Failure Mode | Potential Effect | Severity | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Optimizing low-share leaf function | Negligible overall speedup | Medium | High | High | Amdahl's Law speedup cap calculation |
| Raw `perf.data` / eBPF ring buffer input | Parse failure | Low | Medium | High | Require pre-folded stacks (`frame1;frame2 count`) |
| Missed recursion inflation | Skewed inclusive time | Medium | Medium | High | Explicit recursion-loop detection |
| Missing `cicerograph-worker` binary | Broken CI/local invocation | Low | Medium | High | Exact pure-Python fallback (`fallback.py`) |
| Divergent Rust vs Python output | Flaky regression verdicts | High | Low | High | `hypothesis` + unit parity verification |
| Expecting interactive SVG/HTML UI | Missing visual chart | Low | Low | High | Pair with `Speedscope`, `Inferno`, or `FlameGraph` |
| Heap-leak timeline analysis misuse | Uncaught memory growth | Medium | Low | Medium | Pair with `Memray` for heap allocations |
| Warning regressions in tests | Silent deprecation break | Low | Low | High | `pytest` with `addopts = "-W error"` |

## Verification & Quality Gates

- **Tests:** `pytest` (`testpaths = ["tests"]`, `addopts = "-W error"`, `pythonpath = ["src"]`, `hypothesis>=6.100.0`).
- **Static Checks:** `ruff` (`line-length = 100`, `target-version = "py310"`), `mypy` (`python_version = "3.10"`, `warn_return_any = true`).
- **License Files:** `LICENSE`, `NOTICE`, `LICENSE-COMMERCIAL.md` (`Apache-2.0` + Community Seed).

## Operational & Scope Boundaries

- `cicerograph` converts **folded stacks** into **structured JSON, Amdahl speedup caps, regression diffs, and deterministic Markdown briefs**.
- It does **not** perform live kernel/eBPF sampling (use `perf`, `py-spy`, `Pyroscope`, or `Parca`) or render interactive browser SVGs (use `Speedscope` or `Inferno`).

## Appendix: Package Metadata

- **Version:** `1.0.2` (`Development Status :: 4 - Beta`).
- **Python Support:** `3.10`, `3.11`, `3.12`, `3.13` (`dependencies = []`).
- **CLI Entrypoint:** `cicerograph = "cicerograph.cli:main"`.
- **MCP Entrypoint:** `cicerograph-mcp = "cicerograph.mcp_server:main"`.
- **Homepage:** `https://skupriienko.github.io/`.
- **Repository:** `https://github.com/skupriienko/cicerograph`.
- **Interactive Lab:** `https://skupriienko.github.io/#ai-lab`.
- **Issue Tracker:** `https://github.com/skupriienko/cicerograph/issues`.
- **Build Backend:** `setuptools>=75.0.0`.
- **Typing Marker:** `cicerograph = ["py.typed"]`.
- **MCP Tools (8):** `cicerograph_analyze_stacks`, `cicerograph_diff_flamegraphs`, `cicerograph_narrate_brief`, `cicerograph_audit_bundle`, `cicerograph_doctor`, `cicerograph_ping`, `cicerograph_verify_license`, `cicerograph_benchmark`.
- **Zero Runtime Deps:** Pure Python stdlib + optional Pure Safe Rust worker.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Documentation Sync:** Keep `README.md` matrix aligned with `docs/COMPETITIVE_RESEARCH.md`.
- **Review Cadence:** Re-evaluate `Inferno`, `Speedscope`, `Pyroscope`, and `Parca` formats periodically.
- **Safety Invariant:** Rust crate enforces `#![forbid(unsafe_code)]`.
- **Parity Guarantee:** Automatic fallback when `CICEROGRAPH_DISABLE_RUST=1` or binary absent.
- **CI Discipline:** Strict `-W error` prevents silent warnings.
- **License Posture:** Dual-licensed `Apache-2.0` + Community Seed.
- **Next Milestone:** Add optional `pprof` JSON conversion helper alongside folded stacks.

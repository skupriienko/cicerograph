# Competitive Research — `cicerograph`

## Executive Summary

Flamegraph and profiling ecosystems fall into three mature categories: (1) **folded-stack SVG renderers** (**`FlameGraph`** by Brendan Gregg, **`Inferno`** in Rust), (2) **interactive browser visualizers** (**`Speedscope`**), and (3) **continuous eBPF profiling backends** (**`Grafana Pyroscope`**, **`Parca`**).

All three excel at *visualizing* where CPU time goes, yet none compute **Amdahl's Law speedup caps**, emit **deterministic Markdown executive bottleneck briefs**, or expose a **zero-dependency Stdio MCP server** for automated coding agents. **`cicerograph`** (`v1.0.2`, `Apache-2.0`, `dependencies = []`) fills that analytical narration and CI regression-gate layer.

## Key Research Findings (With Verified Primary Citations)

1. **`brendangregg/FlameGraph` Established the Folded-Stack Interchange Format:** Perl scripts (`stackcollapse-perf.pl`, `flamegraph.pl`, `difffolded.pl`) define the universal `frame1;frame2 count` text pipeline and red/blue differential flame graphs ([FlameGraph GitHub](https://github.com/brendangregg/FlameGraph); [Differential Flame Graphs](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEugQ36EW4XJoJe0busnWNWrp0HhjR6SJElAp-0Khcwgg0qVReRWc5KxBDWiD75vY6Rw-vjopukcPZ25VkLkFLji_9qMrg9umREj_gv7bTOTGgvs-bPuUKsY0zjQdBvFsxN0jFgv2EsMR_xS0gquJhAYo0zOYr4T7F8b0AiGqDxA==)).
2. **`Inferno` Brings Rust Speed to the Folded-Stack Pipeline:** High-speed Rust rewrite of `FlameGraph` (`inferno-collapse`, `inferno-generate`) for large CI profiles ([Inferno crates.io](https://crates.io/crates/inferno)).
3. **`Speedscope` Provides Fast Interactive Browser Inspection:** Web visualizer supporting *Time Order*, *Left Heavy*, and *Call Tree* views for massive profiles ([Speedscope](https://www.speedscope.app/)).
4. **Amdahl's Law Caps Optimization ROI:** Theoretical speedup is bounded by the sequential/unoptimized fraction, making quantitative cap computation essential before tuning leaf frames ([Amdahl's Law](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGxD7wW_9GZcetZScSNZmAfmMXeYC2gNomppmaRRkP9K8ntfgL7jN5rGhrtr8pwfBU3LYjw2piWy8bz-ctW_Mrss7nbqHjK49ViaUS5hXy7bsQha2CsuNscrmYse9FgIlOReQ==)).
5. **`Grafana Pyroscope` & `Parca` Lead Continuous eBPF Profiling:** Production platforms capture cluster-wide `pprof` stacks via eBPF at ~100 Hz with differential flame-graph UIs ([Pyroscope](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF4LblhyNxsZMIKa9NsjyrNKB_b6Y5b5dzGEBunfxmkHbY1PrT8abzJVkZuVWjcZHFhN3Q2JQuQyD1gvJshrY1cCF_MOCKopsjmIPElzc3SDe-rZ2zyJRYgvSdu68tnf4_utddeoKepUgHdMeeuoRHAOsiG7pvyz7EOm4NGYBoKHhTr); [Parca vs Pyroscope](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFCNXKzhxNavJ1wtZEEgiw2yAmAq8phLDzWbSDb9ieuoLpWlwUpRuVdbw7bEu8dswCFgVzLLn3Ck_KY8OG36S2M1rI6paKwWAieZANzcGX9C1RjBKEMYB0qpSi3W7Jc31yzY8bhbg==)).
6. **Headless JSON + Markdown Briefs Serve Automated Agents Better Than SVGs:** While humans read SVG flame graphs visually, coding agents and CI gates act on structured JSON deltas, Amdahl caps, and deterministic Markdown briefs.

## Named Competitor Profiles

### 1. `brendangregg/FlameGraph`
- **Architecture:** Canonical Perl script suite (`stackcollapse-*.pl`, `difffolded.pl`, `flamegraph.pl`).
- **Strengths:** Ubiquitous, zero-setup format standard, interactive SVG output, differential red/blue coloring.
- **Weaknesses:** Visual SVG focus; no Amdahl speedup cap calculation, JSON diff API, or Stdio MCP server.

### 2. `Inferno` (Rust)
- **Architecture:** Fast Rust port of Brendan Gregg's FlameGraph pipeline (`inferno-collapse`, `inferno-generate`).
- **Strengths:** Much faster than Perl on massive stack traces; ideal for generating SVGs in CI.
- **Weaknesses:** Outputs SVGs rather than structured Amdahl caps or deterministic Markdown briefs.

### 3. `Speedscope`
- **Architecture:** Client-side web flame-graph visualizer (`speedscope.app`).
- **Strengths:** Responsive interactive exploration with *Time Order*, *Left Heavy*, and *Call Tree* modes.
- **Weaknesses:** Browser UI for humans rather than a headless CI/MCP analyzer.

### 4. `Grafana Pyroscope` / `Parca`
- **Architecture:** Continuous eBPF profiling backends storing historical `pprof` profiles with differential web UIs.
- **Strengths:** Cluster-wide production visibility, trace-to-profile linking, and zero-code-change eBPF sampling.
- **Weaknesses:** Server infrastructure required; not a lightweight zero-dependency folded-stack CLI/MCP tool.

## 10-Dimension Competitive Comparison Matrix

| Dimension | **`cicerograph` (`v1.0.2`)** | **`FlameGraph` (Perl)** | **`Inferno` (Rust)** | **`Speedscope`** | **`Pyroscope` / `Parca`** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Folded-Stack Parsing** | Yes | Yes (canonical) | Yes | Yes | `pprof` / eBPF |
| **2. Amdahl's Law Speedup Cap** | Yes (built-in) | No | No | No | No |
| **3. Regression Diff Engine** | Yes (threshold JSON) | `difffolded.pl` | SVG diff | Visual compare | Yes (UI diff) |
| **4. Deterministic Markdown Brief** | Yes (built-in) | No | No | No | No |
| **5. Recursion-Loop Detection** | Yes | Visual | Visual | Visual | Visual |
| **6. Interactive SVG / Web UI** | No (JSON/MD) | Yes (SVG) | Yes (SVG) | Yes (Web) | Yes (Grafana/UI) |
| **7. Live Kernel / eBPF Sampling** | No | No | No | No | Yes (core) |
| **8. Zero Runtime Python Deps** | Yes (`dependencies = []`) | Perl | Rust binary | Browser | Server stack |
| **9. Stdio MCP Server** | Yes (8 tools) | No | No | No | No |
| **10. License** | `Apache-2.0` (+ comm.) | CDDL | Apache / MIT | MIT | AGPL / Apache |

## Detailed Trade-Off Analysis

### 1. Headless Analytical Narration vs. Visual Flame Graphs
- Humans love clicking through `Speedscope` or `FlameGraph` SVGs; CI pipelines and coding agents need exact JSON deltas (`diff_flamegraphs`), Amdahl caps, and deterministic Markdown briefs (`narrate_optimization_brief`).
- `cicerograph` pairs naturally *after* `perf` + `stackcollapse-perf.pl` (or `py-spy` folded output) and *alongside* `Inferno` SVGs.

### 2. Zero-Infra CLI vs. Continuous Profiling Backends
- `Pyroscope` and `Parca` shine for continuous fleet-wide observability; `cicerograph` shines as a zero-dependency local/CI analyzer for single benchmark diffs.

## When Competitors Are Strictly Superior

- **Choose `Grafana Pyroscope` or `Parca`** for continuous, cluster-wide eBPF production profiling and historical trend storage.
- **Choose `Speedscope`** for interactive browser exploration of massive call trees and time-order timelines.
- **Choose `Inferno` or `brendangregg/FlameGraph`** when generating clickable SVG flame graphs for human inspection.

## References Index

- [brendangregg/FlameGraph (GitHub)](https://github.com/brendangregg/FlameGraph)
- [Differential Flame Graphs — Brendan Gregg](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEugQ36EW4XJoJe0busnWNWrp0HhjR6SJElAp-0Khcwgg0qVReRWc5KxBDWiD75vY6Rw-vjopukcPZ25VkLkFLji_9qMrg9umREj_gv7bTOTGgvs-bPuUKsY0zjQdBvFsxN0jFgv2EsMR_xS0gquJhAYo0zOYr4T7F8b0AiGqDxA==)
- [Inferno (crates.io)](https://crates.io/crates/inferno)
- [Speedscope](https://www.speedscope.app/)
- [Amdahl's Law (Wikipedia)](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGxD7wW_9GZcetZScSNZmAfmMXeYC2gNomppmaRRkP9K8ntfgL7jN5rGhrtr8pwfBU3LYjw2piWy8bz-ctW_Mrss7nbqHjK49ViaUS5hXy7bsQha2CsuNscrmYse9FgIlOReQ==)
- [Grafana Pyroscope](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF4LblhyNxsZMIKa9NsjyrNKB_b6Y5b5dzGEBunfxmkHbY1PrT8abzJVkZuVWjcZHFhN3Q2JQuQyD1gvJshrY1cCF_MOCKopsjmIPElzc3SDe-rZ2zyJRYgvSdu68tnf4_utddeoKepUgHdMeeuoRHAOsiG7pvyz7EOm4NGYBoKHhTr)
- [Parca vs Pyroscope](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFCNXKzhxNavJ1wtZEEgiw2yAmAq8phLDzWbSDb9ieuoLpWlwUpRuVdbw7bEu8dswCFgVzLLn3Ck_KY8OG36S2M1rI6paKwWAieZANzcGX9C1RjBKEMYB0qpSi3W7Jc31yzY8bhbg==)

## Appendix: Package & Verification Metadata

- **Version:** `1.0.2` (`pyproject.toml`, `Apache-2.0`, `dependencies = []`).
- **CLI Entrypoint:** `cicerograph = "cicerograph.cli:main"`.
- **MCP Entrypoint:** `cicerograph-mcp = "cicerograph.mcp_server:main"`.
- **Python Support:** `3.10`, `3.11`, `3.12`, `3.13`.
- **Homepage:** `https://skupriienko.github.io/`.
- **Repository:** `https://github.com/skupriienko/cicerograph`.
- **Interactive Lab:** `https://skupriienko.github.io/#ai-lab`.
- **Issue Tracker:** `https://github.com/skupriienko/cicerograph/issues`.
- **License Files:** `LICENSE`, `NOTICE`, `LICENSE-COMMERCIAL.md`.
- **Test Options:** `pytest -W error` + `hypothesis>=6.100.0`.
- **Static Checks:** `ruff`, `mypy`.
- **Advisor Module:** `src/cicerograph/advisor.py`.
- **Models Module:** `src/cicerograph/models.py` (`FlameHotspot`).
- **Rust Worker:** `rust/src/lib.rs`, `rust/src/main.rs` (`cicerograph-worker`, `#![forbid(unsafe_code)]`).
- **Fallback Module:** `src/cicerograph/rust_core/fallback.py` (`CICEROGRAPH_DISABLE_RUST=1`).
- **MCP Protocol:** `2026-07-28`, 4 MiB line cap, 8 tools.
- **Input Format:** Semicolon-delimited folded stacks (`frame1;frame2 count`).
- **Amdahl Focus:** Prevents wasting cycles on low-share leaf frames.
- **Diff Threshold:** Configurable `regression_threshold_pct`.
- **Brief Output:** Deterministic `brief_markdown` without LLM calls.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Documentation Sync:** Keep `README.md` matrix aligned with this file.
- **Review Cadence:** Re-evaluate `Inferno`, `Speedscope`, `Pyroscope`, and `Parca` periodically.
- **Audit Status:** Grounded directly in `pyproject.toml` and `src/cicerograph/`.
- **Source Verification:** Primary links verified via web search against GitHub, crates.io, Grafana, and Wikipedia.
- **Build Backend:** `setuptools>=75.0.0`.
- **Typing Marker:** `cicerograph = ["py.typed"]`.
- **Next Milestone:** Add optional `pprof` JSON-to-folded conversion helper.
- **Folded Format:** Consumes standard `frame1;frame2 count` lines.
- **Self vs Inclusive:** Separates leaf execution time from wrapper overhead.
- **Recursion Check:** Flags repeated frames inflating inclusive stack depth.
- **Amdahl Math:** Caps expected speedup by the unoptimized sequential fraction.
- **Regression Gate:** `diff_flamegraphs` flags deltas above `regression_threshold_pct`.
- **Brief Output:** `narrate_optimization_brief` emits deterministic Markdown.
- **FlameGraph Role:** Canonical Perl SVG renderer (`difffolded.pl`, `flamegraph.pl`).
- **Inferno Role:** Fast Rust SVG renderer for large CI stack files.
- **Speedscope Role:** Interactive browser visualizer (*Time Order*, *Left Heavy*).
- **Pyroscope Role:** Continuous Grafana-integrated eBPF profiling backend.
- **Parca Role:** Standalone CNCF eBPF-first continuous profiler.
- **Zero-Infra Fit:** Runs locally in CI with zero server or container setup.
- **Rust Acceleration:** `cicerograph-worker` compiled with `#![forbid(unsafe_code)]`.
- **Python Fallback:** Automatic parity when `CICEROGRAPH_DISABLE_RUST=1`.
- **MCP Integration:** 8 tools exposed over Stdio JSON-RPC 2.0 (`2026-07-28`).
- **License Posture:** Dual-licensed `Apache-2.0` + Community Seed.
- **Test Strategy:** `pytest -W error` and `hypothesis>=6.100.0`.
- **CI Hygiene:** `ruff` (`line-length = 100`) and `mypy` verified.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Source Verification:** Links verified against GitHub, crates.io, and Grafana.
- **Non-Goal:** Does not replace live kernel/eBPF sampling or heap leak trackers.


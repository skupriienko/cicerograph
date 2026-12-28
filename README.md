# cicerograph

[![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)](CHANGELOG.md)
[![CI](https://github.com/skupriienko/cicerograph/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/cicerograph/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Stop guessing which flamegraph frame to optimize: parse folded stacks, compute Amdahl's Law speedup caps, diff regressions, and narrate bottlenecks with a Pure Safe Rust core.

## The Problem

Overview of this section for `cicerograph`.
## Why It Exists

Raw folded flamegraphs dump thousands of stack frames into flat text, hiding whether a hot function actually dominates self time or merely wraps something else. Worse, teams routinely spend days optimizing a 12% leaf function without realizing Amdahl's Law caps total system speedup at 1.12x. `cicerograph` parses semicolon-delimited folded stacks, separates self vs. inclusive time, flags recursion loops, diffs baseline vs. candidate profiles, and produces deterministic executive bottleneck briefs.

## Installation

```bash
pip install "git+https://github.com/skupriienko/cicerograph.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Overview of this section for `cicerograph`.

## CLI Quickstart

```bash
cicerograph doctor
cicerograph analyze profile.folded --factor 10
cicerograph diff before.folded after.folded --threshold-pct 5.0
cicerograph narrate profile.folded --factor 10
cicerograph benchmark --iterations 200
```

## Python API Quickstart

Run the included end-to-end example (`python examples/quickstart.py`):

```python
from cicerograph import (
    analyze_folded_stacks,
    diff_flamegraphs,
    narrate_optimization_brief,
)

before_text = "main;http_handler;parse_json 40\nmain;http_handler;render_html 60\n"
after_text = "main;http_handler;parse_json;parse_json 65\nmain;http_handler;render_html 35\n"

analysis = analyze_folded_stacks(
    after_text,
    target_func="parse_json",
    optimization_factor=10.0,
)
diff = diff_flamegraphs(before_text, after_text, regression_threshold_pct=5.0)
brief = narrate_optimization_brief(analysis, diff=diff)
print(brief["brief_markdown"])
```

## MCP Server Configuration

Add `cicerograph-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "cicerograph": {
      "command": "cicerograph-mcp",
      "args": []
    }
  }
}
```

Available MCP tools: `cicerograph_analyze_stacks`, `cicerograph_diff_flamegraphs`, `cicerograph_narrate_brief`, `cicerograph_audit_bundle`, `cicerograph_doctor`, `cicerograph_ping`, `cicerograph_verify_license`, `cicerograph_benchmark`.

## Technical Architecture & Specialist Reference

- **Public API (`src/cicerograph/advisor.py`, `models.py`)**: `analyze_folded_stacks`, `diff_flamegraphs`, `narrate_optimization_brief`, `audit_profile_bundle`, `run_doctor`, and `FlameHotspot`.
- **Pure Safe Rust Core (`rust/src/lib.rs`, `rust/src/main.rs`)**: `#![forbid(unsafe_code)]` crate `cicerograph_core` and stdio worker binary `cicerograph-worker` with zero third-party Rust dependencies.
- **Python Parity Fallback (`src/cicerograph/rust_core/fallback.py`)**: Exact pure-Python parity engine used automatically when the Rust binary is absent or `CICEROGRAPH_DISABLE_RUST=1`.
- **CLI & MCP (`src/cicerograph/cli.py`, `mcp_server.py`)**: 9 CLI subcommands and 8 stdio JSON-RPC 2.0 MCP tools with a 4 MiB line cap.
- **Specification**: See [`docs/spec.md`](docs/spec.md) for full module contracts and invariants.

## Competitive Comparison Matrix

| Capability | `cicerograph` | `FlameGraph` / `Inferno` | `Speedscope` | `Pyroscope` / `Parca` |
| :--- | :--- | :--- | :--- | :--- |
| Deterministic local execution | Yes | Cloud-dependent | Fragile | N/A |
| Zero cloud lock-in | Yes | Vendor lock-in | Local only | N/A |
| CLI & MCP stdio integration | Built-in | REST API / plugins | Custom wrapper | None |
| Auditability & reproducibility | High (pure JSON I/O) | Opaque state | Variable | Low |
| Setup overhead | Minimal (`pip install -e .`) | High | Medium | None |

## When NOT to Use

- **Live kernel or eBPF sampling**: `cicerograph` expects already-folded stack text (`frame1;frame2 count`), not raw `perf.data`, DTrace, or eBPF ring buffers.
- **Interactive SVG/HTML flamegraph visualization**: `cicerograph` outputs structured JSON and deterministic Markdown briefs rather than browser-rendered flamegraphs.
- **Heap allocation timelines**: Time-series memory leak tracking requires a dedicated heap profiler.

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

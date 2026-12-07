# cicero-flamegraph-advisor

[![CI](https://github.com/skupriienko/cicero-flamegraph-advisor/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/cicero-flamegraph-advisor/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency folded flamegraph & call-stack analyzer, Amdahl's Law speedup calculator, regression differ, and executive bottleneck narrator with Pure Safe Rust core.

## Why It Exists

Raw folded flamegraphs contain thousands of stack frames that obscure where optimization effort actually pays off under Amdahl's Law. `cicero-flamegraph-advisor` parses folded stacks, separates self vs. inclusive hot paths, flags recursion loops, diffs baseline vs. candidate profiles, and narrates executive bottleneck briefs.

## First-Principles Architecture

- **`advisor.py` & `models.py`**:
  - `analyze_folded_stacks` — Parses folded flamegraph stacks, computes self vs. inclusive hot paths, detects recursion, and computes Amdahl's Law maximum speedup.
  - `diff_flamegraphs` — Identifies latency/sample regressions and improvements across two folded profiles.
  - `narrate_optimization_brief` — Generates deterministic executive bottleneck summaries.
  - `audit_profile_bundle` & `run_doctor` — Validates profile bundles and runtime health.
- **`rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker with pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: 9 CLI subcommands (`analyze`, `diff`, `narrate`, `audit-bundle`, `doctor`, `ping`, `verify-license`, `benchmark`, `mcp`) and 8 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/cicero-flamegraph-advisor.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
cicero-flamegraph-advisor doctor
cicero-flamegraph-advisor analyze profile.folded --factor 10
cicero-flamegraph-advisor diff before.folded after.folded
cicero-flamegraph-advisor benchmark --iterations 200
```

## Python API Quickstart

```python
from cicero_flamegraph_advisor import analyze_folded_stacks, diff_flamegraphs

analysis = analyze_folded_stacks("main;parse;lex 120
main;render 30
", speedup_factor=10.0)
diff = diff_flamegraphs(before_text, after_text)
```

## MCP Server Configuration

Add `cicero-flamegraph-advisor-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "cicero-flamegraph-advisor": {
      "command": "cicero-flamegraph-advisor-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.

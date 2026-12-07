# cicero-flamegraph-advisor

Zero-dependency folded flamegraph & call-stack analyzer, Amdahl's Law speedup calculator, regression differ, and executive bottleneck narrator with a Pure Safe Rust (`#![forbid(unsafe_code)]`) worker core, 9-command CLI, and 8-tool MCP server (`protocolVersion 2026-07-28`).

## Features

1. **`analyze_folded_stacks`**: Parses folded flamegraph stacks, computes self vs inclusive hot-paths, detects recursion loops, and calculates Amdahl's Law maximum system speedup.
2. **`diff_flamegraphs`**: Detects latency/sample regressions and improvements across two folded profiles.
3. **`narrate_optimization_brief`**: Generates deterministic executive bottleneck reports.

## CLI (9 Subcommands)

```bash
cicero-flamegraph-advisor analyze profile.folded --factor 10
cicero-flamegraph-advisor diff baseline.folded current.folded
cicero-flamegraph-advisor narrate profile.folded
cicero-flamegraph-advisor audit-bundle bundle.json
cicero-flamegraph-advisor doctor
cicero-flamegraph-advisor ping
cicero-flamegraph-advisor verify-license
cicero-flamegraph-advisor benchmark --iterations 200
cicero-flamegraph-advisor mcp
```

## MCP Server (8 Tools)

Protocol version `2026-07-28`, stdio JSON-RPC 2.0 with a 4 MiB per-line stdin guard:
- `cicero_analyze_stacks`
- `cicero_diff_flamegraphs`
- `cicero_narrate_brief`
- `cicero_audit_bundle`
- `cicero_doctor`
- `cicero_ping`
- `cicero_verify_license`
- `cicero_benchmark`

## License

Dual-contour Open-Core: Apache License 2.0 ([LICENSE](LICENSE)) for the core + Common Paper Commercial License ([LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)) at `$99.00/mo` for enterprise/fleet usage. See [NOTICE](NOTICE).

# Changelog

All notable changes to `cicerograph` will be documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Changed
- Renamed package and repository from `cicero-flamegraph-advisor` (`cicero_flamegraph_advisor`) to `cicerograph` (`cicerograph`), including CLI (`cicerograph`), MCP server (`cicerograph-mcp` with `cicerograph_*` tools), and Pure Safe Rust worker (`cicerograph-worker` / `cicerograph_core`).
- Rewrote `pyproject.toml` description and `README.md` with pain-first framing, verified Python/CLI/MCP quickstarts, technical architecture reference, and non-goals.
- Fixed Python quickstart example argument (`optimization_factor=10.0`) and added `examples/quickstart.py` and `docs/spec.md`.

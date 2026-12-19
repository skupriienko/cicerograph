"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for cicerograph."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .advisor import (
    analyze_folded_stacks,
    audit_profile_bundle,
    diff_flamegraphs,
    narrate_optimization_brief,
    run_doctor,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends, ping_raw

SERVER_NAME = "cicerograph-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "cicerograph_analyze_stacks",
        "description": "Parse folded flamegraph stacks, compute self/inclusive hotspots, recursion, and Amdahl's Law.",
        "inputSchema": {
            "type": "object",
            "required": ["folded_text"],
            "properties": {
                "folded_text": {"type": "string"},
                "target_func": {"type": "string"},
                "optimization_factor": {"type": "number"},
                "top_n": {"type": "integer"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "cicerograph_diff_flamegraphs",
        "description": "Detect latency/sample regressions between baseline and current folded profiles.",
        "inputSchema": {
            "type": "object",
            "required": ["baseline_folded", "current_folded"],
            "properties": {
                "baseline_folded": {"type": "string"},
                "current_folded": {"type": "string"},
                "regression_threshold_pct": {"type": "number"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "cicerograph_narrate_brief",
        "description": "Generate a deterministic executive bottleneck brief from stack analysis and optional diff.",
        "inputSchema": {
            "type": "object",
            "required": ["analysis"],
            "properties": {"analysis": {"type": "object"}, "diff": {"type": "object"}},
        },
    },
    {
        "name": "cicerograph_audit_bundle",
        "description": "Run full stack analysis, optional diff, and executive narration on a profile bundle.",
        "inputSchema": {
            "type": "object",
            "required": ["bundle"],
            "properties": {"bundle": {"type": "object"}, "backend": {"type": "string"}},
        },
    },
    {
        "name": "cicerograph_doctor",
        "description": "Verify Pure Safe Rust worker availability and Rust/Python parity.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "cicerograph_ping",
        "description": "Ping the active Rust or Python backend.",
        "inputSchema": {"type": "object", "properties": {"backend": {"type": "string"}}},
    },
    {
        "name": "cicerograph_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "cicerograph_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    backend = str(args.get("backend", "auto"))
    if name == "cicerograph_analyze_stacks":
        return analyze_folded_stacks(
            str(args["folded_text"]),
            target_func=str(args.get("target_func", "")),
            optimization_factor=float(args.get("optimization_factor", 10.0)),
            top_n=int(args.get("top_n", 10)),
            backend=backend,
        )
    if name == "cicerograph_diff_flamegraphs":
        return diff_flamegraphs(
            str(args["baseline_folded"]),
            str(args["current_folded"]),
            regression_threshold_pct=float(args.get("regression_threshold_pct", 5.0)),
            backend=backend,
        )
    if name == "cicerograph_narrate_brief":
        return narrate_optimization_brief(args["analysis"], diff=args.get("diff"))
    if name == "cicerograph_audit_bundle":
        return audit_profile_bundle(args["bundle"], backend=backend)
    if name == "cicerograph_doctor":
        return run_doctor()
    if name == "cicerograph_ping":
        return ping_raw(backend=backend)
    if name == "cicerograph_verify_license":
        return verify_license_token(args.get("token"))
    if name == "cicerograph_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()

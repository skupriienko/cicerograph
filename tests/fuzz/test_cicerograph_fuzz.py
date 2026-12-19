"""Fuzz-style adversarial input tests for cicerograph."""

from __future__ import annotations

import io
import json
import random

from cicerograph import analyze_folded_stacks, diff_flamegraphs
from cicerograph.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_malformed_and_random_folded_profiles() -> None:
    rng = random.Random(20260731)
    stacks = ["a;b", "a;c", "a;b;a", "# comment", "", "badline", "x;y -5", "x;y NaN"]

    for _ in range(30):
        base_lines = [
            f"{rng.choice(stacks)} {rng.randint(1, 50)}" for _ in range(rng.randint(0, 6))
        ]
        curr_lines = [
            f"{rng.choice(stacks)} {rng.randint(1, 50)}" for _ in range(rng.randint(0, 6))
        ]
        base = "\n".join(base_lines)
        curr = "\n".join(curr_lines)
        assert analyze_folded_stacks(base, backend="rust") == analyze_folded_stacks(
            base, backend="python"
        )
        assert diff_flamegraphs(base, curr, backend="rust") == diff_flamegraphs(
            base, curr, backend="python"
        )


def test_fuzz_mcp_oversize_guard() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 16) + "\n"
    out = io.StringIO()
    run_stdio_server(io.StringIO(oversized), out)
    resp = json.loads(out.getvalue().strip())
    assert resp["error"]["code"] == -32600

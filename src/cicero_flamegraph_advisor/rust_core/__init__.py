"""Rust-first dispatch layer with exact pure-Python fallback parity."""
from __future__ import annotations

import time
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'cicero-flame-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def analyze_folded_stacks_raw(
    folded_text: str,
    *,
    target_func: str = "",
    optimization_factor: float = 10.0,
    top_n: int = 10,
    backend: str = "auto",
) -> dict[str, Any]:
    res = _dispatch(
        "analyze_folded_stacks",
        {
            "folded_text": folded_text,
            "target_func": target_func,
            "optimization_factor": optimization_factor,
            "top_n": top_n,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.analyze_folded_stacks(
            folded_text,
            target_func=target_func,
            optimization_factor=optimization_factor,
            top_n=top_n,
        )
    )


def diff_flamegraphs_raw(
    baseline_folded: str,
    current_folded: str,
    *,
    regression_threshold_pct: float = 5.0,
    backend: str = "auto",
) -> dict[str, Any]:
    res = _dispatch(
        "diff_flamegraphs",
        {
            "baseline_folded": baseline_folded,
            "current_folded": current_folded,
            "regression_threshold_pct": regression_threshold_pct,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.diff_flamegraphs(
            baseline_folded,
            current_folded,
            regression_threshold_pct=regression_threshold_pct,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    sample = "main;parse;parse 40\nmain;render 60\n"
    curr = "main;parse;parse 55\nmain;render 45\n"

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.analyze_folded_stacks(sample)
        fallback.diff_flamegraphs(sample, curr)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            analyze_folded_stacks_raw(sample, backend="rust")
            diff_flamegraphs_raw(sample, curr, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }

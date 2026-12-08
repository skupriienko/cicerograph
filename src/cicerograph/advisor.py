"""High-level flamegraph analysis, regression diffing, and executive narration API."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .rust_core import (
    analyze_folded_stacks_raw,
    diff_flamegraphs_raw,
    ping_raw,
    using_rust_backend,
)


def analyze_folded_stacks(
    folded_text: str,
    *,
    target_func: str = "",
    optimization_factor: float = 10.0,
    top_n: int = 10,
    backend: str = "auto",
) -> dict[str, Any]:
    """Parse folded flamegraph stacks, compute self/inclusive hotspots, recursion, and Amdahl's Law."""
    return analyze_folded_stacks_raw(
        folded_text,
        target_func=target_func,
        optimization_factor=optimization_factor,
        top_n=top_n,
        backend=backend,
    )


def diff_flamegraphs(
    baseline_folded: str,
    current_folded: str,
    *,
    regression_threshold_pct: float = 5.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Detect latency/sample regressions between baseline and current folded profiles."""
    return diff_flamegraphs_raw(
        baseline_folded,
        current_folded,
        regression_threshold_pct=regression_threshold_pct,
        backend=backend,
    )


def narrate_optimization_brief(
    analysis: Mapping[str, Any],
    diff: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a deterministic executive bottleneck brief from flamegraph analysis and optional diff."""
    hot_paths = analysis.get("hot_paths") or []
    top_fn: str | None = hot_paths[0]["function"] if hot_paths else None
    top_self_pct = hot_paths[0]["self_pct"] if hot_paths else 0.0
    target = analysis.get("amdahl_target") or top_fn or "none"
    max_speedup = analysis.get("amdahl_max_speedup", 1.0)
    opt_factor = analysis.get("optimization_factor", 10.0)
    recursions = analysis.get("recursion_loops") or []

    headline = (
        f"Top bottleneck: {top_fn} ({top_self_pct}% self time)"
        if top_fn
        else "No active samples detected in profile"
    )
    amdahl_summary = (
        f"Optimizing '{target}' by {opt_factor}x yields at most {max_speedup}x system speedup (Amdahl's Law)."
    )
    recursion_warning = (
        f"Recursion loops detected in: {', '.join(recursions)}" if recursions else None
    )

    regression_summary: str | None = None
    if diff is not None:
        reg_count = int(diff.get("regression_count", 0))
        if reg_count > 0:
            regs = diff.get("regressions") or []
            top_reg = regs[0]
            regression_summary = (
                f"{reg_count} regression(s) detected; worst: {top_reg['function']} (+{top_reg['delta_pct']}%)."
            )
        else:
            regression_summary = "No regressions above threshold."

    lines = [
        "# Executive Bottleneck Brief",
        f"- **Headline**: {headline}",
        f"- **Amdahl Projection**: {amdahl_summary}",
    ]
    if recursion_warning:
        lines.append(f"- **Recursion Warning**: {recursion_warning}")
    if regression_summary:
        lines.append(f"- **Regression Status**: {regression_summary}")

    return {
        "ok": bool(analysis.get("ok", False)),
        "headline": headline,
        "top_bottleneck": top_fn,
        "amdahl_summary": amdahl_summary,
        "recursion_warning": recursion_warning,
        "regression_summary": regression_summary,
        "brief_markdown": "\n".join(lines),
    }


def audit_profile_bundle(
    bundle: Mapping[str, Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Run stack analysis, optional diff, and executive narration on a profile bundle."""
    folded_text = str(bundle.get("folded_text", ""))
    target_func = str(bundle.get("target_func", ""))
    opt_factor = float(bundle.get("optimization_factor", 10.0))
    analysis = analyze_folded_stacks(
        folded_text, target_func=target_func, optimization_factor=opt_factor, backend=backend
    )
    baseline = bundle.get("baseline_folded")
    diff_res = (
        diff_flamegraphs(str(baseline), folded_text, backend=backend)
        if baseline is not None
        else None
    )
    brief = narrate_optimization_brief(analysis, diff=diff_res)
    return {
        "ok": bool(analysis["ok"] and (diff_res["ok"] if diff_res is not None else True)),
        "analysis": analysis,
        "diff": diff_res,
        "brief": brief,
    }


def run_doctor() -> dict[str, Any]:
    """Verify Rust worker availability and Rust/Python parity."""
    rust_avail = using_rust_backend()
    sample = "main;parse;parse 40\nmain;render 60\n"
    py_res = analyze_folded_stacks(sample, backend="python")
    parity_ok = True
    ping_info = ping_raw(backend="auto")
    if rust_avail:
        rs_res = analyze_folded_stacks(sample, backend="rust")
        parity_ok = py_res == rs_res
    return {
        "ok": parity_ok,
        "rust_available": rust_avail,
        "forbid_unsafe": bool(ping_info.get("forbid_unsafe", True)),
        "parity_ok": parity_ok,
        "version": str(ping_info.get("version", "1.0.1")),
    }

"""Pure-Python fallback implementation with exact Rust parity for cicero-flamegraph-advisor."""
from __future__ import annotations

import math
from typing import Any

VERSION = "1.0.0"


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "forbid_unsafe": True,
        "version": VERSION,
    }


def _round_scale(x: float, scale: float) -> float:
    if not math.isfinite(x) or x == 0.0:
        return 0.0
    sign = -1.0 if x < 0.0 else 1.0
    val = math.floor(abs(x) * scale + 0.5) / scale
    out = sign * val
    return 0.0 if out == 0.0 else out


def _as_float(val: Any, default: float) -> float:
    if isinstance(val, bool) or val is None:
        return default
    if isinstance(val, (int, float)) and math.isfinite(float(val)):
        return float(val)
    return default


def _as_int(val: Any, default: int) -> int:
    if isinstance(val, bool) or val is None:
        return default
    if isinstance(val, int):
        return val
    if isinstance(val, float) and math.isfinite(val) and val.is_integer():
        return int(val)
    return default


def _parse_folded_profile(
    text: str,
) -> tuple[float, dict[str, float], dict[str, float], set[str]]:
    total_samples = 0.0
    self_map: dict[str, float] = {}
    incl_map: dict[str, float] = {}
    recursion_loops: set[str] = set()

    for raw_line in text.splitlines():
        trimmed = raw_line.strip()
        if not trimmed or trimmed.startswith("#"):
            continue
        parts = trimmed.rsplit(maxsplit=1)
        if len(parts) != 2:
            continue
        stack_part, count_part = parts
        try:
            count = float(count_part.strip())
        except ValueError:
            continue
        if not math.isfinite(count) or count <= 0.0:
            continue
        frames = [f.strip() for f in stack_part.split(";") if f.strip()]
        if not frames:
            continue

        total_samples += count
        leaf = frames[-1]
        self_map[leaf] = self_map.get(leaf, 0.0) + count
        seen: set[str] = set()
        for f in frames:
            if f in seen:
                recursion_loops.add(f)
            else:
                seen.add(f)
        for f in seen:
            incl_map[f] = incl_map.get(f, 0.0) + count

    return total_samples, self_map, incl_map, recursion_loops


def analyze_folded_stacks(
    folded_text: str,
    target_func: str = "",
    optimization_factor: float = 10.0,
    top_n: int = 10,
) -> dict[str, Any]:
    target_arg = str(target_func or "").strip()
    opt_factor = max(1.0, _as_float(optimization_factor, 10.0))
    limit = max(1, _as_int(top_n, 10))

    total_samples, self_map, incl_map, recursion_loops = _parse_folded_profile(folded_text or "")
    rows = [
        (self_map.get(fn, 0.0), incl, fn)
        for fn, incl in incl_map.items()
    ]
    rows.sort(key=lambda r: (-r[0], -r[1], r[2]))

    hot_paths: list[dict[str, Any]] = []
    for self_s, incl, fn in rows[:limit]:
        self_pct = _round_scale((self_s / total_samples) * 100.0, 100.0) if total_samples > 0.0 else 0.0
        incl_pct = _round_scale((incl / total_samples) * 100.0, 100.0) if total_samples > 0.0 else 0.0
        hot_paths.append(
            {
                "function": fn,
                "self_samples": _round_scale(self_s, 10000.0),
                "inclusive_samples": _round_scale(incl, 10000.0),
                "self_pct": self_pct,
                "inclusive_pct": incl_pct,
            }
        )

    amdahl_target: str | None = target_arg if target_arg else (rows[0][2] if rows else None)
    target_incl = incl_map.get(amdahl_target, 0.0) if amdahl_target is not None else 0.0
    frac = max(0.0, min(1.0, target_incl / total_samples)) if total_samples > 0.0 else 0.0
    max_speedup = (
        _round_scale(1.0 / ((1.0 - frac) + frac / opt_factor), 10000.0)
        if frac > 0.0
        else 1.0
    )

    return {
        "ok": total_samples > 0.0,
        "total_samples": _round_scale(total_samples, 10000.0),
        "unique_functions": len(incl_map),
        "recursion_loops": sorted(recursion_loops),
        "hot_paths": hot_paths,
        "amdahl_target": amdahl_target,
        "amdahl_fraction": _round_scale(frac, 10000.0),
        "optimization_factor": _round_scale(opt_factor, 10000.0),
        "amdahl_max_speedup": max_speedup,
    }


def diff_flamegraphs(
    baseline_folded: str,
    current_folded: str,
    regression_threshold_pct: float = 5.0,
) -> dict[str, Any]:
    thresh = max(0.0, _as_float(regression_threshold_pct, 5.0))
    b_total, _, b_incl, _ = _parse_folded_profile(baseline_folded or "")
    c_total, _, c_incl, _ = _parse_folded_profile(current_folded or "")

    all_funcs = sorted(set(b_incl) | set(c_incl))
    regressions: list[tuple[float, str, float, float]] = []
    improvements: list[tuple[float, str, float, float]] = []

    for fn in all_funcs:
        b_s = b_incl.get(fn, 0.0)
        c_s = c_incl.get(fn, 0.0)
        b_pct = (b_s / b_total) * 100.0 if b_total > 0.0 else 0.0
        c_pct = (c_s / c_total) * 100.0 if c_total > 0.0 else 0.0
        delta = _round_scale(c_pct - b_pct, 100.0)
        if delta >= thresh:
            regressions.append((delta, fn, _round_scale(b_pct, 100.0), _round_scale(c_pct, 100.0)))
        elif delta <= -thresh:
            improvements.append((delta, fn, _round_scale(b_pct, 100.0), _round_scale(c_pct, 100.0)))

    regressions.sort(key=lambda r: (-r[0], r[1]))
    improvements.sort(key=lambda r: (r[0], r[1]))

    reg_json = [
        {"function": fn, "baseline_pct": bp, "current_pct": cp, "delta_pct": d}
        for d, fn, bp, cp in regressions
    ]
    imp_json = [
        {"function": fn, "baseline_pct": bp, "current_pct": cp, "delta_pct": d}
        for d, fn, bp, cp in improvements
    ]

    return {
        "ok": len(reg_json) == 0,
        "baseline_total_samples": _round_scale(b_total, 10000.0),
        "current_total_samples": _round_scale(c_total, 10000.0),
        "regression_threshold_pct": _round_scale(thresh, 100.0),
        "regression_count": len(reg_json),
        "improvement_count": len(imp_json),
        "regressions": reg_json,
        "improvements": imp_json,
    }

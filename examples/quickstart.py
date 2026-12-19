"""Quickstart example demonstrating cicerograph stack analysis, diffing, and narration."""

from __future__ import annotations

from cicerograph import (
    analyze_folded_stacks,
    diff_flamegraphs,
    narrate_optimization_brief,
    run_doctor,
)

BASELINE = """\
main;http_handler;parse_json 40
main;http_handler;render_html 60
"""

CANDIDATE = """\
main;http_handler;parse_json;parse_json 65
main;http_handler;render_html 35
"""


def main() -> None:
    doctor = run_doctor()
    assert doctor["ok"] is True, doctor

    analysis = analyze_folded_stacks(
        CANDIDATE,
        target_func="parse_json",
        optimization_factor=10.0,
    )
    assert analysis["ok"] is True
    assert analysis["total_samples"] == 100.0
    assert analysis["recursion_loops"] == ["parse_json"]
    assert analysis["amdahl_max_speedup"] > 2.0

    diff = diff_flamegraphs(BASELINE, CANDIDATE, regression_threshold_pct=5.0)
    assert diff["ok"] is False
    assert diff["regression_count"] == 1

    brief = narrate_optimization_brief(analysis, diff=diff)
    assert "Top bottleneck" in brief["headline"]

    print(brief["brief_markdown"])


if __name__ == "__main__":
    main()

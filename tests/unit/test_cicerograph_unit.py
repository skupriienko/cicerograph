"""Unit tests for cicerograph."""

from __future__ import annotations

from cicerograph import (
    FlameHotspot,
    analyze_folded_stacks,
    audit_profile_bundle,
    diff_flamegraphs,
    issue_offline_token,
    narrate_optimization_brief,
    ping_raw,
    run_doctor,
    using_rust_backend,
    verify_license_token,
)


def test_rust_backend_and_analyze_parity() -> None:
    assert using_rust_backend()
    ping_res = ping_raw(backend="rust")
    assert ping_res["pong"] is True
    assert ping_res["forbid_unsafe"] is True

    folded = "main;parse;parse 40\nmain;render 60\n"
    r_res = analyze_folded_stacks(
        folded, target_func="render", optimization_factor=10.0, backend="rust"
    )
    p_res = analyze_folded_stacks(
        folded, target_func="render", optimization_factor=10.0, backend="python"
    )
    assert r_res == p_res
    assert r_res["total_samples"] == 100.0
    assert r_res["recursion_loops"] == ["parse"]
    assert r_res["amdahl_max_speedup"] > 2.0

    hs = FlameHotspot(
        function="render",
        self_samples=60.0,
        inclusive_samples=60.0,
        self_pct=60.0,
        inclusive_pct=60.0,
    ).to_dict()
    assert hs["function"] == "render"


def test_diff_narrate_bundle_and_license() -> None:
    base = "main;parse 40\nmain;render 60\n"
    curr = "main;parse 60\nmain;render 40\n"
    r_diff = diff_flamegraphs(base, curr, regression_threshold_pct=5.0, backend="rust")
    p_diff = diff_flamegraphs(base, curr, regression_threshold_pct=5.0, backend="python")
    assert r_diff == p_diff
    assert r_diff["ok"] is False
    assert r_diff["regression_count"] == 1
    assert r_diff["improvement_count"] == 1

    analysis = analyze_folded_stacks(curr, backend="rust")
    brief = narrate_optimization_brief(analysis, diff=r_diff)
    assert "Top bottleneck" in brief["headline"]
    assert brief["regression_summary"] is not None

    bundle = {"folded_text": curr, "baseline_folded": base, "optimization_factor": 5.0}
    assert audit_profile_bundle(bundle, backend="rust") == audit_profile_bundle(
        bundle, backend="python"
    )
    assert run_doctor()["parity_ok"] is True

    tok = issue_offline_token("acme", "team")
    assert verify_license_token(tok)["valid"] is True
    assert verify_license_token("cicerograph_offline_acme_team_bad")["valid"] is False

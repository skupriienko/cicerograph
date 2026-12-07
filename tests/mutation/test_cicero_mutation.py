"""Mutation-sensitivity tests for cicero-flamegraph-advisor."""
from __future__ import annotations

from cicero_flamegraph_advisor import analyze_folded_stacks, diff_flamegraphs


def test_mutation_recursion_and_regression() -> None:
    no_rec = "main;parse 50\nmain;render 50\n"
    assert analyze_folded_stacks(no_rec)["recursion_loops"] == []

    with_rec = "main;parse;parse 50\nmain;render 50\n"
    assert analyze_folded_stacks(with_rec)["recursion_loops"] == ["parse"]

    assert diff_flamegraphs(no_rec, no_rec)["ok"] is True
    regressed = "main;parse 70\nmain;render 30\n"
    res = diff_flamegraphs(no_rec, regressed, regression_threshold_pct=5.0)
    assert res["ok"] is False
    assert res["regressions"][0]["function"] == "parse"

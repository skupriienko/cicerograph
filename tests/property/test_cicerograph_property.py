"""Property-based tests (Hypothesis) verifying Rust/Python parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from cicerograph import analyze_folded_stacks, diff_flamegraphs

_STACK = st.sampled_from(["main;parse", "main;render", "main;io;read", "main;parse;parse"])


@given(
    lines=st.lists(
        st.tuples(_STACK, st.integers(min_value=1, max_value=100)), min_size=1, max_size=6
    ),
    factor=st.floats(min_value=1.0, max_value=50.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=40, deadline=None)
def test_property_analyze_and_diff_parity(
    lines: list[tuple[str, int]],
    factor: float,
) -> None:
    folded = "\n".join(f"{stk} {cnt}" for stk, cnt in lines)
    r_res = analyze_folded_stacks(folded, optimization_factor=factor, backend="rust")
    p_res = analyze_folded_stacks(folded, optimization_factor=factor, backend="python")
    assert r_res == p_res
    assert r_res["amdahl_max_speedup"] >= 1.0

    assert diff_flamegraphs(folded, folded, backend="rust") == diff_flamegraphs(
        folded, folded, backend="python"
    )

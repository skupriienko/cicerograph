"""cicero-flamegraph-advisor: Folded flamegraph analyzer, Amdahl's Law calculator, and regression differ."""
from __future__ import annotations

from .advisor import (
    analyze_folded_stacks,
    audit_profile_bundle,
    diff_flamegraphs,
    narrate_optimization_brief,
    run_doctor,
)
from .license_guard import issue_offline_token, verify_license_token
from .models import FlameHotspot
from .rust_core import benchmark_backends, ping_raw, using_rust_backend

__version__ = "1.0.0"

__all__ = [
    "FlameHotspot",
    "__version__",
    "analyze_folded_stacks",
    "audit_profile_bundle",
    "benchmark_backends",
    "diff_flamegraphs",
    "issue_offline_token",
    "narrate_optimization_brief",
    "ping_raw",
    "run_doctor",
    "using_rust_backend",
    "verify_license_token",
]

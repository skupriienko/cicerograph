"""Integration tests for 9-command CLI, 8-tool MCP server, 0-Cyrillic, and no-shell-eq."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from cicerograph.cli import main as cli_main
from cicerograph.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_commands_and_mcp_roundtrip(tmp_path: Path) -> None:
    base_file = tmp_path / "base.folded"
    base_file.write_text("main;parse 40\nmain;render 60\n", encoding="utf-8")
    curr_file = tmp_path / "curr.folded"
    curr_file.write_text("main;parse 60\nmain;render 40\n", encoding="utf-8")
    bundle_file = tmp_path / "bundle.json"
    bundle_file.write_text(
        json.dumps(
            {
                "folded_text": "main;parse 60\nmain;render 40\n",
                "baseline_folded": "main;parse 40\nmain;render 60\n",
            }
        ),
        encoding="utf-8",
    )

    assert cli_main(["analyze", str(base_file)]) == 0
    assert cli_main(["diff", str(base_file), str(curr_file)]) == 0
    assert cli_main(["narrate", str(curr_file)]) == 0
    assert cli_main(["audit-bundle", str(bundle_file)]) == 0
    assert cli_main(["doctor"]) == 0
    assert cli_main(["ping"]) == 0
    assert cli_main(["verify-license"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "cicerograph_doctor", "arguments": {}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "cicerograph_benchmark", "arguments": {"iterations": 5}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 4
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 8
    assert resps[2]["result"]["isError"] is False
    assert resps[3]["result"]["isError"] is False


def test_zero_cyrillic_and_no_shell_eq_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            txt = p.read_text(encoding="utf-8")
            assert not cyrillic.search(txt), f"Cyrillic found in {p}"
        if p.suffix == ".py":
            txt = p.read_text(encoding="utf-8")
            assert ("she" + "ll=") not in txt, f"Forbidden substring found in {p}"

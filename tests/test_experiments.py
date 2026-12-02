"""E3 failure evidence and distribution rules; no timing-performance assertion."""
import argparse
import json

import pytest

from experiments import _common, e3_latency


def row(ms, ok=True, warmup=False):
    return dict(elapsed_ms=ms, ok=ok, is_warmup=warmup)


def test_summary_keeps_failures_and_excludes_warmup():
    values = [row(999, warmup=True), row(1), row(3), row(5), row(7), row(None, ok=False)]
    result = _common.timing_summary("E3", "test", values)
    assert (result["attempted"], result["succeeded"], result["failed"]) == (5, 4, 1)
    assert (result["median_ms"], result["q1_ms"], result["q3_ms"], result["iqr_ms"]) == (4, 2, 6, 4)
    assert result["stdev_ms"] == pytest.approx(2.581988897)
    assert _common.timing_summary("E3", "empty", [row(None, False)])["median_ms"] is None
    assert _common.timing_summary("E3", "one", [row(4)])["stdev_ms"] is None


def test_failure_is_saved_without_replacement(tmp_path, monkeypatch):
    metadata = dict(phase="pilot", commit="test", errors=[])
    monkeypatch.setattr(_common, "prepare", lambda *a: (tmp_path, metadata))
    calls = []

    def observe(scenario, mode, options):
        calls.append(mode)
        if mode == "patched":
            raise RuntimeError("injected failure")
        return {"rows": [{"step": i, "pass": True, "ms": 2.0} for i in range(1, 4)], "events": []}

    monkeypatch.setattr(e3_latency.runner, "run_mode", observe)
    assert e3_latency.run(argparse.Namespace(n=2, warmup=1, out=str(tmp_path), phase="pilot")) == 1
    assert len(calls) == 9
    raw = json.loads((tmp_path / "raw.json").read_text(encoding="utf-8"))
    assert len(raw) == 9
    assert all(s["elapsed_ms"] is None for s in raw if s["condition"] == "patched")
    assert metadata["status"] == "incomplete"
    assert len(metadata["errors"]) == 3


def test_main_is_blocked_before_freeze(tmp_path, monkeypatch):
    (tmp_path / "docs/week14").mkdir(parents=True)
    (tmp_path / "docs/week14/FREEZE.md").write_text("STATUS: WAITING\nCOMMIT: pending\n", encoding="utf-8")
    monkeypatch.setattr(_common, "ROOT", tmp_path)
    monkeypatch.setattr(_common, "git", lambda *a: "a" * 40 if a[0] == "rev-parse" else "")
    with pytest.raises(ValueError, match="FREEZE"):
        _common.prepare("E3", argparse.Namespace(out=str(tmp_path), phase="main", n=30, warmup=3))


def test_existing_output_is_not_overwritten(tmp_path):
    (tmp_path / "raw.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="existing run"):
        _common.prepare("E3", argparse.Namespace(out=str(tmp_path), phase="pilot", n=2, warmup=1))

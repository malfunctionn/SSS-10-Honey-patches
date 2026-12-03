"""Standard-library evidence writers shared by week-14 scripts. Owner: D."""
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import re
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("experiment", "condition", "attempted", "succeeded", "failed", "median_ms",
          "stdev_ms", "min_ms", "max_ms", "q1_ms", "q3_ms", "iqr_ms",
          "leaked", "redacted", "decoy_count", "reject_count")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True,
                                   encoding="utf-8", stderr=subprocess.DEVNULL).strip()


def sanitize(value):
    text = str(value)
    for path in (ROOT, Path.home()):
        for spelling in (str(path), path.as_posix()):
            text = text.replace(spelling, "<repo>" if path == ROOT else "<home>")
    return text


def json_write(path, value):
    with Path(path).open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=True, allow_nan=False)
        stream.write("\n")


def prepare(experiment, args):
    """Validate phase/output, then return (output Path, metadata dict)."""
    output = Path(args.out)
    if not output.is_absolute():
        output = ROOT / output
    phase = getattr(args, "phase", None) or ("pilot" if "pilot" in output.parts else "main")
    commit = git("rev-parse", "HEAD")
    dirty_text = git("status", "--porcelain", "--untracked-files=all", "--",
                     "src", "hpsim", "cases", "experiments", "tests", "docs/week14/PROTOCOL.md")
    freeze_metadata = {}
    if phase == "main":
        # The READY declaration must be a later commit than the measured code.
        # Read that committed declaration from the fetched main, not a modified
        # worktree file. This allows an exact detached checkout of COMMIT.
        try:
            manifest_commit = git("rev-parse", "--verify", "refs/remotes/origin/main")
            manifest_ref = "origin/main"
        except subprocess.CalledProcessError:
            manifest_commit = commit
            manifest_ref = "HEAD"
        frozen = git("show", manifest_commit + ":docs/week14/FREEZE.md")
        status = re.search(r"^STATUS:\s*(\S+)", frozen, re.M)
        sha = re.search(r"^COMMIT:\s*([0-9a-f]{40})\s*$", frozen, re.M)
        protocol = re.search(r"^PROTOCOL_COMMIT:\s*([0-9a-f]{40})\s*$", frozen, re.M)
        if not status or status.group(1) != "READY" or not sha or not protocol:
            raise ValueError("main measurement is blocked: committed FREEZE.md is not READY with full hashes")
        if commit != sha.group(1) or dirty_text:
            raise ValueError("use a clean checkout at the exact frozen measurement commit")
        actual_protocol = git("log", "-1", "--format=%H", "--", "docs/week14/PROTOCOL.md")
        if actual_protocol != protocol.group(1):
            raise ValueError("FREEZE protocol hash does not match this measurement checkout")
        try:
            git("merge-base", "--is-ancestor", commit, manifest_commit)
        except subprocess.CalledProcessError as exc:
            raise ValueError("freeze declaration must descend from measured code; use a full clone") from exc
        required = ("e1_redaction.py", "e2_pool.py", "e3_latency.py", "e4_recycle.py")
        if not all((ROOT / "experiments" / name).is_file() for name in required):
            raise ValueError("all four experiment tools must be present before main measurement")
        if getattr(args, "n", 30) != 30 or getattr(args, "warmup", 3) != 3:
            raise ValueError("main timing protocol requires --warmup 3 --n 30")
        if getattr(args, "repeat", 3) != 3:
            raise ValueError("main deterministic protocol requires --repeat 3")
        freeze_metadata = dict(freeze_manifest_ref=manifest_ref, freeze_manifest_commit=manifest_commit)
    if output.exists() and any(p.name != "console.txt" for p in output.iterdir()):
        raise ValueError("output contains an existing run; choose a new --out directory")
    output.mkdir(parents=True, exist_ok=True)
    command = ["py" if sys.platform == "win32" else "python3", "experiments/" + experiment.lower() + {
        "E1": "_redaction.py", "E2": "_pool.py", "E3": "_latency.py", "E4": "_recycle.py"}[experiment]]
    for flag in ("repeat", "warmup", "n"):
        if hasattr(args, flag):
            command += ["--" + flag, str(getattr(args, flag))]
    command += ["--phase", phase, "--out", output.relative_to(ROOT).as_posix()
                if output.is_relative_to(ROOT) else "<external-output>"]
    # Path.is_relative_to is available since Python 3.9.
    return output, {
        "experiment": experiment, "phase": phase, "run_id": output.name,
        "os": platform.system(), "os_version": platform.version(),
        "architecture": platform.machine(), "python_version": platform.python_version(),
        "commit": commit, "dirty": bool(dirty_text), "command": command,
        "protocol_commit": git("log", "-1", "--format=%H", "--", "docs/week14/PROTOCOL.md"),
        "warmup": getattr(args, "warmup", 0),
        "planned_runs": getattr(args, "n", getattr(args, "repeat", 0)),
        "started_at": datetime.now(timezone.utc).isoformat(), "errors": [],
        "execution": "agent_or_operator_command", "human_review": "not_recorded",
        **freeze_metadata,
    }


def timing_summary(experiment, condition, samples):
    """Ignore warmups in aggregates; keep failed attempts in the counts."""
    rows = [s for s in samples if not s["is_warmup"]]
    xs = sorted(s["elapsed_ms"] for s in rows if s["ok"])
    n = len(xs)
    result = dict(experiment=experiment, condition=condition, attempted=len(rows),
                  succeeded=n, failed=len(rows) - n)
    if n:
        middle = n // 2
        lo = xs[:middle] or xs
        hi = xs[middle + (n % 2):] or xs
        q1, q3 = statistics.median(lo), statistics.median(hi)
        result.update(median_ms=statistics.median(xs), stdev_ms=statistics.stdev(xs) if n > 1 else None,
                      min_ms=xs[0], max_ms=xs[-1], q1_ms=q1, q3_ms=q3, iqr_ms=q3 - q1)
    else:
        result.update({key: None for key in FIELDS if key.endswith("_ms")})
    return result


def save_report(output, metadata, samples, summary, notes):
    """Checkpoint every sample; never silently discard a failure."""
    json_write(output / "metadata.json", metadata)
    json_write(output / "raw.json", samples)
    with (output / "summary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)
    with (output / "notes.md").open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(notes)

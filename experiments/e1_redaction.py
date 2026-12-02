"""E1: compare pre-registered per-request redaction expectations. Owner: A."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common
from hpsim import runner

EXPECTED = ROOT / "experiments/expected/e1.json"
FIELDS = ("status", "handled_by", "leaked", "redacted", "forked")


def load_expected():
    data = json.loads(EXPECTED.read_text(encoding="utf-8"))
    if (data.get("experiment") != "E1" or data.get("mode") != "honeypatched"
            or data.get("pool") != 2 or data.get("repeat") != 3):
        raise ValueError("unexpected E1 preregistered experiment settings")
    if len(data.get("conditions", [])) != 9:
        raise ValueError("expected exactly nine conditions")
    seen = set()
    for item in data["conditions"]:
        key = (item["scenario"], item["redact"])
        if key in seen:
            raise ValueError("duplicate E1 condition")
        seen.add(key)
        if item["redact"] not in ("on", "off", "nofreed"):
            raise ValueError("unknown redact policy")
        scenario_path = ROOT / item["path"]
        if not scenario_path.is_file():
            raise ValueError("missing case: " + item["path"])
        scenario = runner.load_scenario(scenario_path)
        if len(runner.request_steps(scenario["steps"])) != len(item["requests"]):
            raise ValueError("request count differs from preregistered expectations")
    if {k[0] for k in seen} != {"attack", "freed_session", "leak_freed"}:
        raise ValueError("unexpected scenario set")
    return data


def observe(item):
    """Always use the original scenario unchanged and override only the two options."""
    scenario = runner.load_scenario(ROOT / item["path"])
    options = dict(scenario.get("options", {}))
    options.update(pool=2, redact=item["redact"])
    result = runner.run_mode(scenario, "honeypatched", options)
    rows = result["rows"]
    observations = []
    if len(rows) != len(item["requests"]):
        raise ValueError("request row count differs from expectation")
    for actual, expected in zip(rows, item["requests"]):
        got = {name: actual.get(name) for name in FIELDS}
        got["step"] = actual["step"]
        want = {name: expected[name] for name in FIELDS}
        want["step"] = expected["step"]
        mismatch = [field for field in ("step",) + FIELDS if got[field] != want[field]]
        observations.append({"step": expected["step"], "actual": got,
                             "expected": want, "match": not mismatch,
                             "mismatch_fields": mismatch})
    return observations


def summary_rows(samples, conditions):
    result = []
    for item in conditions:
        condition = item["scenario"] + "/" + item["redact"]
        trial_rows = [s for s in samples if s["condition"] == condition]
        for req in item["requests"]:
            step = req["step"]
            seen = [next((r for r in s["observations"].get("requests", [])
                          if r["step"] == step), None) for s in trial_rows]
            matched = [r for r in seen if r is not None and r["match"]]
            row = {"experiment": "E1", "condition": condition + "/request_" + str(step),
                   "attempted": len(trial_rows), "succeeded": len(matched),
                   "failed": len(trial_rows) - len(matched)}
            if len(trial_rows) > 0 and len(matched) == len(trial_rows):
                vals = {(r["actual"]["leaked"], r["actual"]["redacted"]) for r in matched}
                if len(vals) == 1:
                    row["leaked"], row["redacted"] = next(iter(vals))
            result.append(row)
    return result


def run(args):
    pre = load_expected()
    if args.repeat != 3:
        raise ValueError("E1 protocol requires exactly three repetitions per condition")
    output, metadata = _common.prepare("E1", args)
    if metadata["phase"] == "pilot":
        pilot = ROOT / "results/week14/pilot/A"
        if not output.is_relative_to(pilot):
            raise ValueError("pilot output must be inside results/week14/pilot/A/")
    metadata.update(mode="honeypatched", pool=2, redaction_policies=pre["policies"],
                    preregistered_expectations="experiments/expected/e1.json")
    samples = []
    console = []
    interrupted = False

    def checkpoint():
        completed = (not interrupted and len(samples) == 9 * args.repeat
                     and all(s["ok"] for s in samples))
        metadata["status"] = "complete" if completed else "incomplete"
        notes = (
            "# E1 redaction observations\n\n"
            "- Phase: `{}`; code commit: `{}`.\n"
            "- Fixed: honeypatched, pool=2; one fresh proxy per sample.\n"
            "- Nine case/policy conditions x three repetitions = 27 trials; no warmups.\n"
            "- The preregistered expectations are in `experiments/expected/e1.json`.\n"
            "- Actual per-request status, handled_by, leaked, redacted and forked are in `raw.json`.\n"
            "- `summary.csv` separates requests; mismatch and failed attempts stay in raw.json.\n"
            "- A scenario's original expect is intentionally NOT used to judge policy overrides.\n"
            "- Simulated secrets are fixed teaching data, not real credentials.\n"
            "- This is a {} run, not evidence of the official Windows/macOS main measurement.\n"
            "- Status: {}.\n".format(metadata["phase"], metadata["commit"],
                                       metadata["phase"], metadata["status"])
        )
        _common.save_report(output, metadata, samples,
                            summary_rows(samples, pre["conditions"]), notes)
        with (output / "console.txt").open("w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(console) + ("\n" if console else ""))
        return completed

    checkpoint()
    for item in pre["conditions"]:
        condition = item["scenario"] + "/" + item["redact"]
        for attempt in range(1, args.repeat + 1):
            sample = {"condition": condition, "attempt": attempt, "is_warmup": False,
                      "ok": False, "observations": {"requests": []},
                      "elapsed_ms": None, "error": None}
            try:
                sample["observations"]["requests"] = observe(item)
                sample["ok"] = all(row["match"] for row in sample["observations"]["requests"])
                if not sample["ok"]:
                    sample["error"] = "preregistered observation mismatch"
            except KeyboardInterrupt:
                interrupted = True
                sample["error"] = "interrupted"
            except Exception as exc:
                sample["error"] = _common.sanitize(type(exc).__name__ + ": " + str(exc))
            if sample["error"]:
                metadata["errors"].append({"condition": condition,
                                          "attempt": attempt, "error": sample["error"]})
            samples.append(sample)
            line = "{} attempt={} {}".format(condition, attempt,
                                             "OK" if sample["ok"] else "FAIL")
            console.append(line)
            print(line, flush=True)
            checkpoint()
            if interrupted:
                break
        if interrupted:
            break
    complete = checkpoint()
    line = "COMPLETE" if complete else "INCOMPLETE"
    console.append(line)
    checkpoint()
    print(line, flush=True)
    return 0 if complete else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--phase", choices=("pilot", "main"))
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.repeat != 3:
        parser.error("--repeat must be 3 for the fixed E1 protocol")
    try:
        return run(args)
    except (OSError, ValueError) as exc:
        parser.error(_common.sanitize(exc))


if __name__ == "__main__":
    sys.exit(main())

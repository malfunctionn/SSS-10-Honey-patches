"""E3: correctness-checked attack request timing. Owner: D."""
import argparse
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common
from hpsim import runner

MODES = ("unpatched", "patched", "honeypatched")


def run(args):
    output, metadata = _common.prepare("E3", args)
    scenario = runner.load_scenario(ROOT / "cases/fixed/attack.json")
    samples = []
    console = []
    interrupted = False

    def checkpoint():
        summary = [_common.timing_summary("E3", mode, [s for s in samples if s["condition"] == mode])
                   for mode in MODES]
        complete = (not interrupted and len(samples) == 3 * (args.n + args.warmup)
                    and all(s["ok"] for s in samples))
        metadata["status"] = "complete" if complete else "incomplete"
        notes = ("# E3 latency measurement\n\nPhase: %s\n\nCode commit: `%s`\n\n"
                 "Timed interval: HTTP request start to body reception for attack request 2.\n"
                 "Each sample starts a fresh proxy; all scenario expectations are checked.\n"
                 "Warmups remain in raw.json but are excluded from statistics.\n"
                 "Failures are retained, use null timing, and are not replaced.\n"
                 "This result does not establish an attacker's decoy detection accuracy.\n\n"
                 "Status: %s\n" % (metadata["phase"], metadata["commit"], metadata["status"]))
        _common.save_report(output, metadata, samples, summary, notes)
        with (output / "console.txt").open("w", encoding="utf-8", newline="\n") as stream:
            stream.write("\n".join(console) + "\n")
        return complete

    checkpoint()
    for mode in MODES:
        for position in range(args.warmup + args.n):
            warmup = position < args.warmup
            sample = dict(condition=mode, attempt=position + 1 if warmup else position - args.warmup + 1,
                          is_warmup=warmup, ok=False, observations={}, elapsed_ms=None, error=None)
            try:
                observed = runner.run_mode(scenario, mode, dict(scenario.get("options", {})))
                rows = observed["rows"]
                sample["observations"] = observed
                if len(rows) != 3 or not all(row["pass"] for row in rows):
                    raise ValueError("scenario correctness failed; see observations.rows")
                request = next(row for row in rows if row["step"] == 2)
                if not isinstance(request["ms"], (float, int)) or not math.isfinite(request["ms"]) or request["ms"] < 0:
                    raise ValueError("invalid request timing")
                sample.update(ok=True, elapsed_ms=request["ms"])
            except KeyboardInterrupt:
                interrupted = True
                sample["error"] = "interrupted"
            except Exception as exc:
                sample["error"] = _common.sanitize(type(exc).__name__ + ": " + str(exc))
            if sample["error"]:
                metadata["errors"].append(dict(condition=mode, attempt=sample["attempt"],
                                               is_warmup=warmup, error=sample["error"]))
            samples.append(sample)
            line = "%s %s %d %s %s" % (mode, "warmup" if warmup else "sample", sample["attempt"],
                                            "OK" if sample["ok"] else "FAIL", sample["elapsed_ms"])
            console.append(line)
            print(line, flush=True)
            checkpoint()
            if interrupted:
                break
        if interrupted:
            break
    complete = checkpoint()
    final = "COMPLETE" if complete else "INCOMPLETE"
    console.append(final)
    checkpoint()
    print(final, flush=True)
    return 0 if complete else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--phase", choices=("pilot", "main"))
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.n < 1 or args.warmup < 0:
        parser.error("n must be positive and warmup must be nonnegative")
    try:
        return run(args)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())

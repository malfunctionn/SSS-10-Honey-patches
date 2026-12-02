"""E2 pilot: compare direct decoy pool capacity across sizes 0, 1 and 2."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common
from hpsim.pool import Pool

EXPECTED = ROOT / "experiments/expected/e2.json"
SIZES = (0, 1, 2)


def observe(size, expected, observations):
    labels = observations["assignments"] = []
    pool = Pool(size, ["--mode", expected["mode"], "--redact", expected["redact"]])
    try:
        for number in range(1, expected["attempts_per_pool"] + 1):
            client = "client-{}".format(number)
            decoy = pool.acquire(client)
            labels.append({"client": client, "slot": decoy.name if decoy else None,
                           "assignment": "assigned" if decoy else "no_slot"})
        names = [row["slot"] for row in labels if row["slot"] is not None]
        totals = {"decoy_count": len(names), "reject_count": len(labels) - len(names)}
        state = pool.status()
        observations.update(pool=state, totals=totals)
        if totals != observations["expected"] or len(set(names)) != len(names):
            raise ValueError("pool assignment did not match the preregistered capacity")
        if {row["name"] for row in state if row["state"] == "running"} != set(names):
            raise ValueError("assigned slots were not held through the end of the trial")
    finally:
        pool.close()


def run(args):
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    output, metadata = _common.prepare("E2", args)
    metadata["measurement"] = expected["measurement"]
    samples = []
    lines = []
    notes = (
        "# E2 direct pool pilot\n\n"
        "Each trial creates a fresh pool and holds every successful assignment until all "
        "three attempts finish. Expected totals: experiments/expected/e2.json. "
        "A rejection here means the pool returned no slot. HTTP status and proxy fork_result "
        "were unmeasured. See raw.json for individual assignments and pool state.\n"
    )

    def checkpoint():
        summary = []
        for size in SIZES:
            condition = "pool={}".format(size)
            rows = [sample for sample in samples if sample["condition"] == condition]
            succeeded = sum(sample["ok"] for sample in rows)
            row = dict(experiment="E2", condition=condition, attempted=len(rows),
                       succeeded=succeeded, failed=len(rows) - succeeded)
            if len(rows) == args.repeat and succeeded == len(rows):
                row.update(rows[0]["observations"]["totals"])
            summary.append(row)
        metadata["status"] = (
            "complete" if len(samples) == len(SIZES) * args.repeat
            and all(sample["ok"] for sample in samples) else "incomplete"
        )
        _common.save_report(output, metadata, samples, summary, notes)
        with (output / "console.txt").open("w", encoding="utf-8", newline="\n") as stream:
            stream.writelines(line + "\n" for line in lines)

    checkpoint()
    for size in SIZES:
        condition = "pool={}".format(size)
        for attempt in range(1, args.repeat + 1):
            observations = {"expected": expected["conditions"][str(size)]}
            sample = dict(condition=condition, attempt=attempt, is_warmup=False,
                          observations=observations, ok=False, elapsed_ms=None, error=None)
            interrupted = False
            try:
                observe(size, expected, observations)
                sample["ok"] = True
            except (Exception, KeyboardInterrupt) as exc:
                interrupted = isinstance(exc, KeyboardInterrupt)
                sample["error"] = _common.sanitize(type(exc).__name__ + ": " + str(exc))
                metadata["errors"].append(dict(condition=condition, attempt=attempt,
                                               error=sample["error"]))
            samples.append(sample)
            detail = sample["error"] or observations["totals"]
            line = "{} {} {} {}".format(condition, attempt, "OK" if sample["ok"] else "FAIL", detail)
            lines.append(line)
            print(line, flush=True)
            checkpoint()
            if interrupted:
                return 1
    return 0 if metadata["status"] == "complete" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--phase", choices=("pilot",), default="pilot")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("repeat must be positive")
    try:
        return run(args)
    except (OSError, ValueError) as exc:
        parser.error(_common.sanitize(exc))


if __name__ == "__main__":
    sys.exit(main())

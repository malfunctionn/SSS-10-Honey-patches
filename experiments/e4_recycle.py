"""E4 pilot: time a local decoy slot from direct release to availability."""
import argparse
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common
from hpsim import config
from hpsim.pool import Pool

POLL_INTERVAL = 0.01
CONDITION = "pool=1"


def observe(observations):
    pool = Pool(1, ["--mode", "honeypatched", "--redact", "on"])
    try:
        decoy = pool.acquire("client-1")
        observations["before"] = pool.status()
        if decoy is None or observations["before"] != [{"name": decoy.name, "state": "running"}]:
            raise ValueError("expected the only slot to be running before release")
        start = time.perf_counter()
        pool.release(decoy)
        deadline = start + config.READY_TIMEOUT
        while True:
            state = pool.status()
            now = time.perf_counter()
            observations["last_status"] = state
            if now > deadline:
                raise TimeoutError("released slot did not become available within READY_TIMEOUT")
            if state == [{"name": decoy.name, "state": "available"}]:
                break
            time.sleep(min(POLL_INTERVAL, deadline - now))

        replacement = pool.acquire("verification")
        observations["old_process_exited"] = decoy.proc.poll() is not None
        observations["replacement_running"] = (
            replacement is not None and replacement.name == decoy.name
            and replacement.proc is not decoy.proc and replacement.proc.poll() is None
        )
        if not observations["old_process_exited"] or not observations["replacement_running"]:
            raise ValueError("available slot did not have a live replacement process")
        return (now - start) * 1000
    finally:
        pool.close()


def run(args):
    output, metadata = _common.prepare("E4", args)
    metadata.update(measurement="direct_pool_api", poll_interval_seconds=POLL_INTERVAL,
                    timeout_seconds=config.READY_TIMEOUT)
    samples = []
    lines = []
    notes = (
        "# E4 direct pool pilot\n\n"
        "Timed interval: immediately before Pool.release() to observing the same slot "
        "available through Pool.status(). It covers release, child exit and startup, READY, "
        "thread scheduling and polling delay. Client disconnect and HTTP polling were "
        "unmeasured. Raw data include warmups and failed attempts. Warmups are excluded "
        "from the summary, and failed timings are null. See raw.json and summary.csv.\n"
    )

    def checkpoint():
        metadata["status"] = (
            "complete" if len(samples) == args.warmup + args.n
            and all(sample["ok"] for sample in samples) else "incomplete"
        )
        summary = [_common.timing_summary("E4", CONDITION, samples)]
        _common.save_report(output, metadata, samples, summary, notes)
        with (output / "console.txt").open("w", encoding="utf-8", newline="\n") as stream:
            stream.writelines(line + "\n" for line in lines)

    checkpoint()
    for position in range(args.warmup + args.n):
        warmup = position < args.warmup
        attempt = position + 1 if warmup else position - args.warmup + 1
        sample = dict(condition=CONDITION, attempt=attempt, is_warmup=warmup, ok=False,
                      observations={}, elapsed_ms=None, error=None)
        interrupted = False
        try:
            sample["elapsed_ms"] = observe(sample["observations"])
            sample["ok"] = True
        except (Exception, KeyboardInterrupt) as exc:
            interrupted = isinstance(exc, KeyboardInterrupt)
            sample["error"] = _common.sanitize(type(exc).__name__ + ": " + str(exc))
            metadata["errors"].append(dict(condition=CONDITION, attempt=attempt,
                                           is_warmup=warmup, error=sample["error"]))
        samples.append(sample)
        detail = sample["error"] or "{:.3f} ms".format(sample["elapsed_ms"])
        line = "{} {} {} {}".format("warmup" if warmup else "sample", attempt,
                                     "OK" if sample["ok"] else "FAIL", detail)
        lines.append(line)
        print(line, flush=True)
        checkpoint()
        if interrupted:
            return 1
    return 0 if metadata["status"] == "complete" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--phase", choices=("pilot",), default="pilot")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.n < 1 or args.warmup < 0:
        parser.error("n must be positive and warmup must be nonnegative")
    try:
        return run(args)
    except (OSError, ValueError) as exc:
        parser.error(_common.sanitize(exc))


if __name__ == "__main__":
    sys.exit(main())

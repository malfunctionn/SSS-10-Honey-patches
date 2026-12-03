"""E2: decoy pool capacity (pool 0/1/2) under three held attack connections."""
import argparse
from contextlib import ExitStack, closing
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common, _pool_fixture
from hpsim import config, runner

EXPECTED = ROOT / "experiments/expected/e2.json"
SIZES = (0, 1, 2)


def observe(size, expected, observations):
    # 사전 예상: 공격 연결 세 개가 먼저 받은 슬롯을 계속 점유하면,
    # 풀 크기 0/1/2에서 decoy 배정 건수는 0/1/2, 400 건수는 3/2/1이다.
    # 실행 순서: 새 hpsim 프록시(honeypatched, redact=on, pool=size) →
    # A/B/C 연결에서 차례로 attack.json ② 공격 → 연결 세 개를 열어 둔 채
    # HTTP 상태, 프록시 이벤트, 노출 수, /pool 상태를 대조 → 모두 닫고 close 기록 확인.
    labels = observations["assignments"] = []
    observations["input"] = {"case": _pool_fixture.ATTACK_CASE, "request": _pool_fixture.ATTACK_STEP}
    with _pool_fixture.running_proxy(size, expected["mode"], expected["redact"]) as state, ExitStack() as clients:
        for _ in range(expected["attempts_per_pool"]):
            connection = clients.enter_context(closing(_pool_fixture.client(state)))
            labels.append(_pool_fixture.attack(state, connection, {}))
        names = [row["event"]["backend"] for row in labels
                 if row["event"] and row["event"]["handled_by"] == "decoy"]
        totals = {"decoy_count": len(names), "reject_count": len(labels) - len(names)}
        slots = runner.fetch_pool(state.control_port)
        observations.update(pool=slots, totals=totals,
                            fork_results=[row["event"]["fork_result"] if row["event"] else None
                                          for row in labels],
                            leaked=sum(row["leaked"] for row in labels))
        if totals != observations["expected"] or len(set(names)) != len(names):
            raise ValueError("pool assignment did not match the preregistered capacity")
        if {slot["name"] for slot in slots if slot["state"] == "running"} != set(names):
            raise ValueError("assigned slots were not held through the end of the trial")
        for index, row in enumerate(labels):
            outcome = "assigned" if index < size else "no_slot"
            want = expected["proxy_observations"][outcome]
            event = row["event"]
            if not event or not row["kept_open"] or row["status"] != want["status"]:
                raise ValueError("{}: unexpected HTTP status or connection state".format(row["conn_id"]))
            if any(event[key] != value for key, value in want.items()):
                raise ValueError("{}: unexpected proxy event".format(row["conn_id"]))
            if row["leaked"] != expected["leaked_per_request"]:
                raise ValueError("{}: leaked {} real secrets".format(row["conn_id"], row["leaked"]))
        clients.close()
        for row in labels:
            runner._wait_close_event(state.control_port, row["conn_id"], config.READY_TIMEOUT)
        observations["close_events"] = len(labels)


def run(args):
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    output, metadata = _common.prepare("E2", args)
    metadata["measurement"] = "hpsim_proxy_heartbeat_attack"
    samples = []
    lines = []
    notes = (
        "# E2 decoy pool capacity\n\n"
        "Phase: {}\n\nCode commit: `{}`\n\n"
        "Each trial starts a fresh hpsim proxy (honeypatched, redact=on) with pool 0, 1 or 2. "
        "Three connections send request 2 of cases/fixed/attack.json in turn and stay open, "
        "so earlier decoys stay held. Each response is checked for HTTP status, proxy event "
        "(handled_by, fork_result), real-secret leaks and the /pool state. "
        "Expectations are in experiments/expected/e2.json; per-connection fork_result values "
        "are in raw.json.\n".format(metadata["phase"], metadata["commit"])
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
                row["leaked"] = rows[0]["observations"]["leaked"]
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
    parser.add_argument("--phase", choices=("pilot", "main"))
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

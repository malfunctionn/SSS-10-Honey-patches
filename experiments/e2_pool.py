"""E2 pilot: verify proxy routing and exhaustion across pool sizes 0, 1 and 2."""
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
    # 사전 예상: 요청 세 건이 먼저 받은 슬롯을 계속 점유하면,
    # 풀 크기 0/1/2에서 배정 건수는 0/1/2, 배정 불가 건수는 3/2/1이다.
    # 실행 순서: 새 프록시와 풀 → A/B/C 순서로 정상 GET →
    # 연결 세 개를 열어 둔 채 HTTP 상태, fork_result, 슬롯 상태를 대조 → 정리.
    # 테스트 백엔드가 모의 세션을 넘기며, 배정 실패 때는 HTTP 400을 응답한다.
    labels = observations["assignments"] = []
    with _pool_fixture.running_proxy(size, expected["mode"], expected["redact"]) as state, ExitStack() as clients:
        for number in range(1, expected["attempts_per_pool"] + 1):
            connection = clients.enter_context(closing(_pool_fixture.client(state)))
            row = {}
            labels.append(row)
            _pool_fixture.request(state, connection, "c{}".format(number), row)
        names = [row["event"]["backend"] for row in labels
                 if row["event"] and row["event"]["handled_by"] == "decoy"]
        totals = {"decoy_count": len(names), "reject_count": len(labels) - len(names)}
        slots = runner.fetch_pool(state.control.server_port)
        observations.update(pool=slots, totals=totals)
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
        clients.close()
        for row in labels:
            runner._wait_close_event(state.control.server_port, row["conn_id"], config.UPSTREAM_TIMEOUT)
        with state.synthetic_target.lock:
            observations["target_sessions_remaining"] = len(state.synthetic_target.sessions)
        if observations["target_sessions_remaining"]:
            raise ValueError("test target retained sessions after client disconnect")


def run(args):
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    output, metadata = _common.prepare("E2", args)
    metadata["measurement"] = "synthetic_proxy_integration"
    samples = []
    lines = []
    notes = (
        "# E2 synthetic proxy pilot\n\n"
        "A fresh loopback proxy receives three ordinary GET requests on separate connections. "
        "A test backend requests a handoff for each and supplies HTTP 400 when a handoff fails. "
        "All connections remain open until their responses, proxy events and pool state are checked. "
        "The production heartbeat trigger is outside this pilot. See experiments/expected/e2.json "
        "and raw.json for expectations and individual observations.\n"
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

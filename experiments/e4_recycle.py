"""E4: time a decoy slot from attacker disconnect to /pool availability (pool=1)."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common, _pool_fixture
from hpsim import config, runner

POLL_INTERVAL = 0.01
CONDITION = "pool=1"


def observe(observations):
    # 실행 순서: 새 hpsim 프록시(honeypatched, redact=on, pool=1) → c1에서 attack.json ② 공격으로
    # 포크(acquire → checkpoint·redaction → restore → 재전송) → 유일한 슬롯이 running인지 확인 →
    # c1 close → 같은 슬롯이 available로 돌아올 때까지 /pool 폴링.
    # 사전 예상: 반납된 슬롯은 기존 미끼 종료와 새 미끼 READY 뒤 같은 이름으로 available이 된다.
    # 복귀 시간의 고정 기대값은 두지 않으며 READY_TIMEOUT을 관측 한도로 둔다.
    observations["input"] = {"case": _pool_fixture.ATTACK_CASE, "request": _pool_fixture.ATTACK_STEP}
    with _pool_fixture.running_proxy(1) as state:
        control = state.control_port
        with closing(_pool_fixture.client(state)) as connection:
            request = observations["request"] = _pool_fixture.attack(state, connection, {})
            event = request["event"]
            if (not event or event["fork_result"] != "ok" or event["handled_by"] != "decoy"
                    or request["status"] != 200 or not request["kept_open"] or request["leaked"]):
                raise ValueError("attack connection did not stay open on a decoy")
            decoy = event["backend"]
            observations["before"] = runner.fetch_pool(control)
            if observations["before"] != [{"name": decoy, "state": "running"}]:
                raise ValueError("expected the only slot to be running before release")
            # 시간 구간: 클라이언트 close 직전부터 /pool에서 같은 슬롯의 available 첫 관측까지.
            # 앞서 완료한 포크·복원은 제외하고, 소켓 종료 전달·반납·종료·기동·READY·폴링 지연은 포함한다.
            start = time.perf_counter()
            connection.close()
        deadline = start + config.READY_TIMEOUT
        while True:
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                raise TimeoutError("released slot did not become available within READY_TIMEOUT")
            status, body = runner.control_call(control, "GET", "/pool",
                                               timeout=min(remaining, config.UPSTREAM_TIMEOUT))
            if status != 200:
                raise ValueError("GET /pool returned {}".format(status))
            slots = json.loads(body)
            now = time.perf_counter()
            observations["last_status"] = slots
            if now > deadline:
                raise TimeoutError("released slot did not become available within READY_TIMEOUT")
            if slots == [{"name": decoy, "state": "available"}]:
                break
            time.sleep(min(POLL_INTERVAL, deadline - now))

        # 타이머 종료 후 검증: 프록시 close 기록, 그리고 새 연결의 공격이 같은 슬롯으로 포크되는지.
        runner._wait_close_event(control, request["conn_id"], config.READY_TIMEOUT)
        observations["proxy_close_event"] = True
        with closing(_pool_fixture.client(state)) as connection:
            again = observations["verification"] = _pool_fixture.attack(state, connection, {})
        event = again["event"]
        observations["replacement_serves"] = bool(
            event and event["fork_result"] == "ok" and event["backend"] == decoy and again["status"] == 200
        )
        if not observations["replacement_serves"]:
            raise ValueError("available slot did not accept the next attack")
        return (now - start) * 1000


def run(args):
    output, metadata = _common.prepare("E4", args)
    metadata.update(measurement="hpsim_proxy_heartbeat_attack", poll_interval_seconds=POLL_INTERVAL,
                    timeout_seconds=config.READY_TIMEOUT)
    samples = []
    lines = []
    notes = (
        "# E4 decoy slot recycle time\n\n"
        "Phase: {}\n\nCode commit: `{}`\n\n"
        "Each attempt starts a fresh hpsim proxy (honeypatched, redact=on, pool=1) and forks c1 "
        "onto the only decoy with request 2 of cases/fixed/attack.json before timing begins. "
        "The interval starts immediately before closing the client connection and ends "
        "when GET /pool reports the same slot available (0.01 s polling, READY_TIMEOUT limit). "
        "It includes disconnect delivery, release, child exit and startup, READY and polling "
        "delay, so it is not a pure process start time or the paper's container recycle time. "
        "After timing, a new connection's attack must fork onto the same slot. "
        "Raw data include warmups and failed attempts. Warmups are excluded "
        "from the summary, and failed timings are null. See raw.json and summary.csv.\n"
        .format(metadata["phase"], metadata["commit"])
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
    parser.add_argument("--phase", choices=("pilot", "main"))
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

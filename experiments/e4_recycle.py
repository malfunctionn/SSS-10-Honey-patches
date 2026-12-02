"""E4 pilot: time a local decoy slot from client close to proxy availability."""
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
    # 실제 연결의 순서: 미끼 사전 기동 → 배정 → 기존 미끼에 세션 상태 복원 →
    # 연결 사용 → 연결 종료·슬롯 반납 → 미끼 재생성 → 다시 배정 가능.
    # 이 pilot에서는 테스트 백엔드가 정상 GET을 미끼에 넘겨 슬롯을 점유한다.
    # 사전 예상: running 슬롯을 반납하면 기존 미끼가 종료되고,
    # 같은 이름의 슬롯이 새 미끼의 READY 이후 available로 돌아온다.
    # 복귀 시간의 고정 기대값은 두지 않으며 READY_TIMEOUT을 관측 한도로 둔다.
    with _pool_fixture.running_proxy(1) as state, closing(_pool_fixture.client(state)) as connection:
        control = state.control.server_port
        request = observations["request"] = {}
        _pool_fixture.request(state, connection, "c1", request)
        event = request["event"]
        if not event or event["fork_result"] != "ok" or request["status"] != 200 or not request["kept_open"]:
            raise ValueError("test connection did not stay open on a decoy")
        decoy = state.decoy_of("c1")
        observations["before"] = runner.fetch_pool(control)
        if decoy is None or observations["before"] != [{"name": decoy.name, "state": "running"}]:
            raise ValueError("expected the only slot to be running before release")
        # 시간 구간: 클라이언트 close 직전부터 /pool에서 같은 슬롯의 available 첫 관측까지.
        # 앞서 완료한 상태 복원은 제외하고, 소켓 종료 전달과 HTTP 조회 지연은 포함한다.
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
            if slots == [{"name": decoy.name, "state": "available"}]:
                break
            time.sleep(min(POLL_INTERVAL, deadline - now))

        # 타이머 종료 후 기존 미끼의 종료와 후속 배정 가능 여부를 검증한다.
        runner._wait_close_event(control, "c1", config.UPSTREAM_TIMEOUT)
        observations["proxy_close_event"] = True
        replacement = state.pool.acquire("verification")
        observations["old_process_exited"] = decoy.proc.poll() is not None
        observations["replacement_running"] = (
            replacement is not None and replacement.name == decoy.name
            and replacement.proc is not decoy.proc and replacement.proc.poll() is None
        )
        if not observations["old_process_exited"] or not observations["replacement_running"]:
            raise ValueError("available slot did not have a live replacement process")
        return (now - start) * 1000


def run(args):
    output, metadata = _common.prepare("E4", args)
    metadata.update(measurement="synthetic_proxy_integration", poll_interval_seconds=POLL_INTERVAL,
                    timeout_seconds=config.READY_TIMEOUT)
    samples = []
    lines = []
    notes = (
        "# E4 synthetic proxy pilot\n\n"
        "A test backend hands off an ordinary GET before timing begins. "
        "The interval starts immediately before closing the client connection and ends "
        "when GET /pool reports the same slot available. It includes disconnect delivery, "
        "release, child exit and startup, READY and polling delay. "
        "Raw data include warmups and failed attempts. Warmups are excluded "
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

import threading

import pytest

from hpsim import pool as pool_module


# 미끼 반납 -> 새 프로세스 기동 직전에 대기 -> 재배정, 기동 실패, 풀 종료 시 동작 검증.
# 입력: monkeypatch와 재생성 조건(outcome). 출력: 없음(None), 상태나 자식 수명이 기대와 다르면 실패.
@pytest.mark.parametrize("outcome", ["ready", "failure", "close"])
def test_single_slot_recycling(monkeypatch, outcome):
    args = ["--mode", "honeypatched"]
    pool = pool_module.Pool(1, args)
    first = pool.acquire("first")
    spawn = pool_module.proc.spawn
    starting = threading.Event()
    proceed = threading.Event()
    children = []
    workers = []

    def gated_spawn(module, argv):
        workers.append(threading.current_thread())
        starting.set()
        assert proceed.wait(10)
        assert first.proc.poll() is not None
        assert argv == args + ["--context", "decoy", "--name", first.name]
        if outcome == "failure":
            raise RuntimeError("simulated startup failure")
        child, ready = spawn(module, argv)
        children.append(child)
        return child, ready

    monkeypatch.setattr(pool_module.proc, "spawn", gated_spawn)
    try:
        pool.release(first)
        assert starting.wait(10)
        assert pool.status() == [{"name": first.name, "state": "recycling"}]
        assert pool.acquire("second") is None
        pool.release(first)
        worker, = workers
        if outcome == "close":
            # close()가 풀을 닫고 작업을 기다리는 시점에 새 프로세스의 기동을 허용한다.
            join = worker.join

            def allow_startup_then_join():
                proceed.set()
                join(10)

            monkeypatch.setattr(worker, "join", allow_startup_then_join)
            pool.close()
            assert not worker.is_alive()
            assert children[0].poll() is not None
            assert pool.acquire("second") is None
            return
        proceed.set()
        worker.join(10)
        assert not worker.is_alive()
        if outcome == "failure":
            assert pool.status()[0]["state"] == "recycling"
            assert pool.acquire("second") is None
            return
        second = pool.acquire("second")
        assert second.name == first.name == "decoy-1"
        assert second.proc is children[0] and second.proc is not first.proc
        pool.release(first)
        assert second.conn_id == "second"
        assert second.proc.poll() is None
        assert pool.acquire("third") is None
    finally:
        proceed.set()
        pool.close()
    assert all(child.poll() is not None for child in children)

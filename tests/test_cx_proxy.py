"""SPEC 11.4 counterexamples owned by C: C09, C10, C14, C15, C16, C20. Owner: C.

Expected results below are copied from SPEC v1.5 11.4 before running anything.
If a test fails, the expectation stays as written; the cause is analysed per 11.5.

| ID  | 기대 결과 (11.4절, 실행 전 작성) |
|-----|------------------------------------------------------------------------------|
| C09 | 세 mode 모두 404 `not found\\n`. 백엔드 힙이 응답에 나오면 안 됨 |
| C10 | honeypatched: 두 번째 요청도 decoy, 200 `abc`, forked=false, fork_result=none. 본문이 unpatched와 같음 |
| C14 | 502 `bad gateway\\n` 후 연결 종료, 미끼는 recycling (수정 전: 응답 없이 연결만 끊김) |
| C15 | 11.2절 표 그대로: 마지막 요청은 closed=true, 미끼는 available로 복귀 |
| C16 | 마지막 요청은 closed=true, 미끼 반납 (수정 전: 그대로 응답 예상) |
| C20 | 종료 직후 hpsim 프로세스 0개 (수정 전: 0.6~2초 이상 남음, Windows 관찰) |

C09, C10, C15, C16 run D's scenario files through runner's public API
(their `expect` was committed from the same table). C14 runs the proxy in-process
so the test can kill the decoy's Popen. C20 spawns the real proxy like runner does.
"""
import base64
from contextlib import contextmanager
import http.client
import json
import subprocess
import sys
import time

import pytest

from hpsim import config, proc, proxy as proxy_mod, runner
from hpsim.memory import initial_heap

HOST = "127.0.0.1"
HEADER_NAMES = {"server", "date", "content-type", "content-length"}
ATTACK = {"payload": "hi", "len": 64}
FAKE_64 = b"hi..............SRVMEM::tok_a9bd82d091d5d37etok_6d6ecbe54f5f762b"


# ---------------------------------------------------------------- helpers

def control(port, method, path, body=None):
    conn = http.client.HTTPConnection(HOST, port, timeout=10)
    try:
        raw = None if body is None else json.dumps(body).encode("utf-8")
        conn.request(method, path, body=raw)
        resp = conn.getresponse()
        return resp.status, resp.read()
    finally:
        conn.close()


def get_json(port, path):
    status, body = control(port, "GET", path)
    assert status == 200
    return json.loads(body.decode("utf-8"))


def post_heartbeat(conn, body):
    raw = json.dumps(body).encode("utf-8")
    conn.request("POST", "/heartbeat", body=raw, headers={"Content-Type": "application/json"})
    resp = conn.getresponse()
    return resp, resp.read()


def server_closed(conn, wait=2.0):
    """True when the proxy has closed this keep-alive connection (EOF on the socket)."""
    sock = conn.sock
    if sock is None:
        return True
    sock.settimeout(wait)
    try:
        return sock.recv(1) == b""
    except (ConnectionError, OSError):
        return True


def wait_until(predicate, wait=float(config.READY_TIMEOUT)):
    deadline = time.monotonic() + wait
    while True:
        value = predicate()
        if value or time.monotonic() >= deadline:
            return value
        time.sleep(0.05)


def run_file(name):
    scenario = runner.load_scenario("scenarios/extra/%s.json" % name)
    result = runner.run_scenario(scenario)
    bad = ["%s step %s: %s" % (r["mode"], r["step"], r["mismatches"])
           for r in result["rows"] if not r["pass"]]
    return result, bad + result["errors"]


@contextmanager
def spawned_proxy(mode="honeypatched", pool=2, idle=config.IDLE_TIMEOUT,
                  session=config.SESSION_TIMEOUT):
    child, info = proc.spawn("hpsim.proxy", [
        "--mode", mode, "--redact", "on", "--pool", str(pool),
        "--idle-timeout", str(idle), "--session-timeout", str(session)])
    ctl = int(info["control_port"])
    try:
        yield child, int(info["public_port"]), ctl
    finally:
        proc.stop(child, shutdown=lambda: control(ctl, "POST", "/shutdown"))


# ---------------------------------------------------------------- C09

def test_c09_internal_path_variants():
    result, bad = run_file("internal_path_variants")
    assert bad == []
    secrets = [r.value for r in initial_heap().records]
    for row in result["rows"]:
        body = base64.b64decode(row["body_b64"])
        assert (row["status"], body) == (404, b"not found\n")
        assert not any(s in body for s in secrets)     # no backend heap in the response


# ---------------------------------------------------------------- C10

def test_c10_attack_then_normal():
    result, bad = run_file("attack_then_normal")
    assert bad == []
    rows = {(r["mode"], r["step"]): r for r in result["rows"]}
    second = rows[("honeypatched", 2)]
    assert (second["status"], second["handled_by"], second["forked"], second["fork_result"]) \
        == (200, "decoy", False, "none")
    assert second["body_b64"] == rows[("unpatched", 2)]["body_b64"]


# ---------------------------------------------------------------- C14

@contextmanager
def inprocess_proxy(pool=1):
    """The real proxy servers in this process, so the test owns the decoy Popen."""
    state = proxy_mod.start("honeypatched", "on", pool,
                            config.IDLE_TIMEOUT, config.SESSION_TIMEOUT)
    try:
        yield state
    finally:
        state.shutdown()


def test_c14_decoy_dies_gives_502_and_closes():
    with inprocess_proxy(pool=1) as state:
        pub, ctl = state.public.server_port, state.control.server_port
        conn = http.client.HTTPConnection(HOST, pub, timeout=10)
        try:
            resp, body = post_heartbeat(conn, ATTACK)
            assert (resp.status, body) == (200, FAKE_64)
            decoy = state.decoy_of("c1")
            assert decoy is not None and decoy.name == "decoy-1"
            decoy.proc.kill()           # simulate a crash; not the normal stop path
            decoy.proc.wait()

            conn.request("GET", "/session")
            resp = conn.getresponse()
            body = resp.read()
            assert (resp.status, body) == (502, b"bad gateway\n")
            assert {k.lower() for k, _ in resp.getheaders()} == HEADER_NAMES
            assert server_closed(conn)
            assert get_json(ctl, "/pool") == [{"name": "decoy-1", "state": "recycling"}]
        finally:
            conn.close()
        last = [e for e in get_json(ctl, "/events") if e["type"] == "request"][-1]
        assert (last["status"], last["handled_by"], last["backend"]) == (502, "decoy", "decoy-1")


# ---------------------------------------------------------------- GET /pool (9.2)

def test_get_pool_lists_decoys():
    with spawned_proxy(pool=2) as (_child, _pub, ctl):
        assert get_json(ctl, "/pool") == [{"name": "decoy-1", "state": "available"},
                                          {"name": "decoy-2", "state": "available"}]
    with spawned_proxy(mode="patched", pool=2) as (_child, _pub, ctl):
        assert get_json(ctl, "/pool") == []          # non-honeypatched forces pool=0 (6)


# ---------------------------------------------------------------- C15

def test_c15_idle_timeout_scenario():
    """Full 11.2 row. The wait_pool step also needs B's regeneration (8)."""
    _result, bad = run_file("idle_timeout")
    assert bad == []


def test_c15_idle_timeout_releases_decoy():
    """C's part of C15: the proxy closes an idle connection and releases its decoy."""
    with spawned_proxy(pool=1, idle=0.3) as (_child, pub, ctl):
        conn = http.client.HTTPConnection(HOST, pub, timeout=10)
        try:
            resp, body = post_heartbeat(conn, ATTACK)
            assert (resp.status, body) == (200, FAKE_64)
            assert server_closed(conn, wait=3.0)
        finally:
            conn.close()
        assert wait_until(lambda: any(e["type"] == "close" and e["conn_id"] == "c1"
                                      for e in get_json(ctl, "/events")))
        assert get_json(ctl, "/pool")[0]["state"] != "running"


# ---------------------------------------------------------------- C16

def test_c16_session_timeout_scenario():
    _result, bad = run_file("session_timeout")
    assert bad == []


def test_c16_session_timeout_releases_decoy():
    with spawned_proxy(pool=1, session=0.3) as (_child, pub, ctl):
        conn = http.client.HTTPConnection(HOST, pub, timeout=10)
        try:
            resp, body = post_heartbeat(conn, ATTACK)
            assert (resp.status, body) == (200, FAKE_64)
            time.sleep(0.6)
            with pytest.raises((http.client.HTTPException, OSError)):
                conn.request("GET", "/session")
                conn.getresponse().read()
        finally:
            conn.close()
        assert wait_until(lambda: any(e["type"] == "close" and e["conn_id"] == "c1"
                                      for e in get_json(ctl, "/events")))
        assert get_json(ctl, "/pool")[0]["state"] != "running"


# ---------------------------------------------------------------- C20

def _child_pids(parent):
    """PIDs of parent's direct children. Windows branch not run by the author (macOS)."""
    if sys.platform == "win32":
        cmd = ["powershell", "-NoProfile", "-Command",
               "Get-CimInstance Win32_Process -Filter \"ParentProcessId=%d\" "
               "| ForEach-Object { $_.ProcessId }" % parent]
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8").stdout
        return {int(x) for x in out.split()}
    out = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True,
                         encoding="utf-8").stdout
    pairs = (line.split() for line in out.splitlines() if line.strip())
    return {int(pid) for pid, ppid in pairs if int(ppid) == parent}


def _alive(pids):
    if not pids:
        return set()
    if sys.platform == "win32":
        cmd = ["powershell", "-NoProfile", "-Command",
               "Get-Process -Id %s -ErrorAction SilentlyContinue | ForEach-Object { $_.Id }"
               % ",".join(str(p) for p in pids)]
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8").stdout
        return {int(x) for x in out.split()}
    out = subprocess.run(["ps", "-o", "pid=", "-p", ",".join(str(p) for p in pids)],
                         capture_output=True, text=True, encoding="utf-8").stdout
    return {int(x) for x in out.split()}


def test_c20_no_children_left_right_after_shutdown():
    child, info = proc.spawn("hpsim.proxy", [
        "--mode", "honeypatched", "--redact", "on", "--pool", "2",
        "--idle-timeout", str(config.IDLE_TIMEOUT),
        "--session-timeout", str(config.SESSION_TIMEOUT)])
    ctl, pub = int(info["control_port"]), int(info["public_port"])
    try:
        pids = _child_pids(child.pid)
        assert len(pids) == 3                          # target, decoy-1, decoy-2
        conn = http.client.HTTPConnection(HOST, pub, timeout=10)
        resp, _body = post_heartbeat(conn, ATTACK)
        assert resp.status == 200
        conn.close()                                   # runner closes clients first
    finally:
        # Same order as runner.run_mode: POST /shutdown, then close stdin, wait, kill.
        proc.stop(child, shutdown=lambda: control(ctl, "POST", "/shutdown"))
    assert child.poll() is not None
    assert _alive(pids) == set()                       # 11.4: 0 right after exit

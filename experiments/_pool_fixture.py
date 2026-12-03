"""Real-proxy driver shared by E2 and E4.

Starts `hpsim.proxy` as a child process (same as runner.run_mode) and sends the
over-read heartbeat from cases/fixed/attack.json (request 2), so the fork goes
through the production target, /fork/acquire, /fork/restore and replay path.
"""
from contextlib import contextmanager
import http.client
from pathlib import Path

from hpsim import config, proc, runner

ROOT = Path(__file__).resolve().parents[1]
ATTACK_CASE = "cases/fixed/attack.json"
ATTACK_STEP = 2  # 1-based request index: {"payload": "hi", "len": 64}


def attack_step():
    steps = runner.request_steps(runner.load_scenario(ROOT / ATTACK_CASE)["steps"])
    step = steps[ATTACK_STEP - 1]
    return {"method": step["method"], "path": step["path"], "body": step["body"]}


class RunningProxy:
    def __init__(self, child, info):
        self.child = child
        self.public_port = int(info["public_port"])
        self.control_port = int(info["control_port"])
        self.seen = set()
        self.conn_ids = []


@contextmanager
def running_proxy(size, mode="honeypatched", redact="on"):
    options = {"pool": size, "redact": redact}
    child, info = proc.spawn("hpsim.proxy", runner.proxy_args(mode, options))
    state = RunningProxy(child, info)
    try:
        yield state
    finally:
        proc.stop(child, shutdown=lambda: runner.control_call(state.control_port, "POST", "/shutdown"))


def client(state):
    return http.client.HTTPConnection(runner.HOST, state.public_port, timeout=config.READY_TIMEOUT)


def attack(state, connection, observation):
    """Send the attack on `connection`; the proxy numbers connections c1, c2, ... in open order."""
    conn_id = "c{}".format(len(state.conn_ids) + 1)
    state.conn_ids.append(conn_id)
    response = runner.send_request(connection, attack_step())
    observation.update(conn_id=conn_id, status=response["status"], body_len=response["body_len"],
                       closed=response["closed"], ms=response["ms"])
    observation["event"] = runner._new_request_event(
        state.control_port, conn_id, state.seen, 0.5 if response["closed"] else runner.EVENT_WAIT
    )
    # Count real secrets other than the attacker's own session token (spec 10.2).
    secrets = runner.secrets_for(conn_id, list(state.conn_ids), runner.static_secrets())
    observation["leaked"] = runner.count_leaked(response["body"], secrets)
    observation["kept_open"] = not response["closed"] and connection.sock is not None
    return observation

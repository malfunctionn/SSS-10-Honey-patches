"""Loopback integration fixture for the E2 and E4 pilots."""
from contextlib import ExitStack, contextmanager
import http.client
import json
from threading import Thread

from hpsim import config, honeypatch, proxy, runner
from hpsim.memory import Heap
from hpsim.pool import Pool


class SyntheticTarget(proxy.QuietHandler):
    """Hand off an ordinary test connection with an initially empty heap."""

    def do_GET(self):
        if self.path != "/index.html":
            self.send_plain(404, b"", "text/plain")
            return
        state = self.server.target_state
        session = honeypatch.hp_init(state, self.headers["X-HP-Conn"])
        try:
            honeypatch.hp_fork(state, session)
        except honeypatch.SessionForked:
            self.send_response(204)
            self.send_header("X-HP-Forked", "1")
            self.end_headers()
            return
        self.send_plain(400, config.REJECT_BODY, "text/plain")

    def do_POST(self):
        if self.path != "/_hp/close":
            self.close_connection = True
            self.send_plain(404, b"", "text/plain")
            return
        body = self.rfile.read(int(self.headers["Content-Length"]))
        conn_id = json.loads(body)["conn_id"]
        honeypatch.terminate(self.server.target_state, conn_id)
        self.send_plain(200, b"", "text/plain")


def serve(stack, server):
    stack.callback(server.server_close)
    thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
    thread.start()
    stack.callback(server.shutdown)


@contextmanager
def running_proxy(size, mode="honeypatched", redact="on"):
    state = proxy.ProxyState(mode, redact, config.IDLE_TIMEOUT, config.SESSION_TIMEOUT)
    with ExitStack() as stack:
        state.control = proxy.make_server(proxy.ControlHandler, state)
        serve(stack, state.control)
        target = proxy.make_server(SyntheticTarget, state)
        target.target_state = honeypatch.ServerState(
            "target", mode, redact, "fixture", state.control.server_port, Heap()
        )
        state.synthetic_target = target.target_state
        serve(stack, target)
        state.target_port = target.server_port
        state.pool = Pool(size, ["--mode", mode, "--redact", redact])
        stack.callback(state.pool.close)
        state.public = proxy.make_server(proxy.PublicHandler, state)
        serve(stack, state.public)
        yield state


def client(state):
    return http.client.HTTPConnection(proxy.HOST, state.public.server_port,
                                      timeout=config.UPSTREAM_TIMEOUT)


def request(state, connection, conn_id, observation):
    response = runner.send_request(connection, {"method": "GET", "path": "/index.html"})
    observation.update(conn_id=conn_id, status=response["status"])
    # The proxy publishes the event just after sending the response.
    observation["event"] = runner._new_request_event(
        state.control.server_port, conn_id, set(), runner.EVENT_WAIT
    )
    observation["kept_open"] = connection.sock is not None

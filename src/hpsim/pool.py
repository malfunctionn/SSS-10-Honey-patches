"""Manage the lifetime and assignment of decoy server processes."""
from dataclasses import dataclass
from subprocess import Popen
import threading
from typing import Optional

from . import proc


@dataclass
class Decoy:
    name: str
    port: int
    proc: Popen
    state: str
    conn_id: Optional[str] = None


class Pool:
    # 지정 개수의 미끼 실행 -> READY 확인 -> available 상태로 등록.
    # 입력: 미끼 개수와 서버 실행 인자 목록. 출력: 없음(None), 풀 초기화 완료.
    def __init__(self, size: int, server_args: list) -> None:
        if type(size) is not int or size < 0:
            raise ValueError("size must be a nonnegative integer")
        self._lock = threading.Lock()
        self._decoys = []
        self._workers = set()
        self._server_args = list(server_args)
        self._closed = False
        try:
            for number in range(1, size + 1):
                name = "decoy-{}".format(number)
                self._decoys.append(self._spawn(name))
        except Exception:
            self.close()
            raise

    # 저장한 서버 인자로 미끼 실행 -> READY에서 포트 확인 -> 배정 가능한 미끼 객체 생성.
    # 입력: 미끼 이름. 출력: 새 Decoy. 포트 검증에 실패하면 자식을 종료하고 예외를 전달한다.
    def _spawn(self, name: str) -> Decoy:
        args = self._server_args + ["--context", "decoy", "--name", name]
        child, ready = proc.spawn("hpsim.server", args)
        try:
            port = ready["port"]
            if type(port) is not int or not 0 < port < 65536:
                raise ValueError("invalid decoy port")
            return Decoy(name, port, child, "available")
        except Exception:
            proc.stop(child)
            raise

    # 번호가 가장 작은 available 미끼 선택 -> 연결 배정 -> running으로 변경.
    # 입력: 점유할 연결 ID. 출력: 배정된 Decoy, 배정 불가 시 None.
    def acquire(self, conn_id: str) -> Optional[Decoy]:
        with self._lock:
            if not self._closed:
                for decoy in self._decoys:
                    if decoy.state == "available":
                        decoy.state, decoy.conn_id = "running", conn_id
                        return decoy
        return None

    # 현재 배정된 객체인지 확인 -> 재생성 작업 시작 -> 락을 놓기 전에 점유 해제.
    # 입력: 연결이 반납한 Decoy. 출력: 없음(None), 새 미끼의 READY를 기다리지 않고 반환.
    def release(self, decoy: Decoy) -> None:
        with self._lock:
            if self._closed or decoy.state != "running":
                return
            for index, current in enumerate(self._decoys):
                if current is decoy:
                    worker = threading.Thread(target=self._recycle, args=(index, decoy), daemon=True)
                    self._workers.add(worker)
                    try:
                        worker.start()
                    except RuntimeError:
                        self._workers.remove(worker)
                        raise
                    decoy.state, decoy.conn_id = "recycling", None
                    return

    # 기존 프로세스 종료 -> 같은 이름으로 기동 -> READY 확인 후 같은 슬롯의 객체 교체.
    # 입력: 슬롯 번호와 반납된 Decoy. 출력: 없음(None), 기동 실패 시 슬롯은 recycling 상태로 유지.
    def _recycle(self, index: int, old: Decoy) -> None:
        try:
            proc.stop(old.proc)
            with self._lock:
                if self._closed:
                    return
            try:
                replacement = self._spawn(old.name)
            except (RuntimeError, OSError, KeyError, ValueError):
                return
            with self._lock:
                if not self._closed:
                    self._decoys[index] = replacement
                    return
            proc.stop(replacement.proc)
        finally:
            with self._lock:
                self._workers.discard(threading.current_thread())

    # 풀 상태를 잠금 안에서 조회 -> 미끼별 이름과 상태 목록 생성.
    # 입력: 인자 없음, 현재 풀 참조. 출력: 이름과 상태를 담은 사전 목록.
    def status(self) -> list:
        with self._lock:
            return [{"name": d.name, "state": d.state} for d in self._decoys]

    # 풀 사용 중단 -> 재생성 작업이 맡은 자식 정리를 기다림 -> 나머지 미끼 종료.
    # 입력: 인자 없음, 현재 풀 참조. 출력: 없음(None), 모든 미끼 프로세스 정리 완료.
    def close(self) -> None:
        with self._lock:
            self._closed = True
            workers = list(self._workers)
            active = [d.proc for d in self._decoys if d.state != "recycling"]
            for decoy in self._decoys:
                decoy.state, decoy.conn_id = "recycling", None
        for worker in workers:
            worker.join()
        for child in active:
            proc.stop(child)

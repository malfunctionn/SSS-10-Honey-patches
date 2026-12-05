# SSS 10조 Honey-patches 최종보고서

- **대상 논문**: F. Araujo, K. W. Hamlen, S. Biedermann, S. Katzenbeisser, *"From Patches to Honey-Patches: Lightweight Attacker Misdirection, Deception, and Disinformation"*, ACM CCS 2014, DOI `10.1145/2660267.2660329`
- **저장소**: [github.com/malfunctionn/SSS-10-Honey-patches](https://github.com/malfunctionn/SSS-10-Honey-patches)
- **실제 측정 코드·프로토콜 커밋**: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5` ([FREEZE.md](../docs/week14/FREEZE.md), [PROTOCOL.md](../docs/week14/PROTOCOL.md))
- **원자료 취합 기준 `main`**: `42e916f59fba00c1bfc4759037148abada5a494e` (Mac PR #17 포함) / **교차 검증 인계 `main`**: `704c4b77c6244bd02fe1c41e64bc46bde4d62b93` (PR #18, 문서·취합 JSON만 변경, 실행 코드 무변경)
- **보고서 작성 기준일**: 2026-12-05 (보고서 본문·그림·PDF 작성 및 로컬 검증: Antigravity `neon` 모델)

---

## 1. 문제와 핵심 아이디어

### 1.1 문제 정의와 원논문의 접근

전통적인 보안 패치는 취약한 입력을 감지하면 요청을 거부하거나 연결을 끊는다. 이 방식은 비밀 유출은 막지만, 공격자에게 패치 적용 사실이 그대로 드러난다. 공격자는 실패 원인을 파악해 다른 취약점으로 이동하거나 공격 표면을 다시 탐색할 수 있다. Araujo 등(ACM CCS 2014)은 취약 지점에 단순 차단 대신 허니패치(honey-patch)를 두는 방식을 제안했다. 공격 입력이 감지되면 정상 요청을 처리하던 원본 서버(target)에서 공격자 세션의 상태를 체크포인트하고, 다른 사용자의 민감한 메모리를 가짜 값으로 치환(redaction)한 뒤, 미리 준비해 둔 미끼(decoy)로 세션을 옮겨 공격 요청을 계속 응답하게 만든다. 정상 사용자는 원본 서버에 남고, 공격자는 자신이 공격에 성공했다고 믿은 채 격리된 미끼 안에서 가짜 정보를 받는다.

### 1.2 시뮬레이터의 목표와 세 모드의 동일 입력 대조

`honeypatch-sim`은 원논문의 세션 포크, 상태 복원, 메모리 치환, 미끼 풀 운용 절차를 단일 호스트의 로컬 프로세스로 모사하는 시뮬레이터이다([docs/SPEC.md](../docs/SPEC.md) 1절). 실제 Heartbleed 취약 Apache 서버나 LXC·CRIU 컨테이너 격리를 구현한 도구가 아니라, 같은 공격 입력에 대해 미패치(`unpatched`), 일반 패치(`patched`), 허니패치(`honeypatched`) 세 모드가 어떻게 갈라지는지 결정적으로 검증하는 데 범위를 한정했다.

표 1은 11주차 고정 사례인 [cases/fixed/attack.json](../cases/fixed/attack.json)의 세 요청을 양 OS 본측정에서 실행한 실제 관측값이다. 연결 A가 ① 정상 요청 `{"payload":"hello","len":5}`, ② 과다 읽기 공격 `{"payload":"hi","len":64}`, ③ 상태 조회 `GET /session`을 순서대로 보낸다.

**표 1. 동일 공격 입력(`cases/fixed/attack.json`)에 대한 세 모드 관측 비교** (단위: 바이트/건, 각 1회 시나리오, 예열 없음, 실패 0, 출처: [windows/regression/demo.json](../results/week14/windows/regression/demo.json), [macos/regression/demo.json](../results/week14/macos/regression/demo.json))

| 단계 | 모드 | 상태 | 처리 주체 | 포크 / 치환 / 노출 | 응답 본문(요약·실측값) |
|---|---|---:|---|---|---|
| ① 정상 | 세 모드 공통 | 200 | `target` | `no` / 0 / 0 | `hello` (5B) |
| ② 공격 | `unpatched` | 200 | `target` | `no` / 0 / **2** | `hillo...........SRVMEM::tok_alice_7f3a9c2e51tok_bob_c41d88e0a7f2` (64B) |
| ② 공격 | `patched` | 400 | `target` | `no` / 0 / 0 | `heartbeat rejected\n` (19B) |
| ② 공격 | `honeypatched` | 200 | **`decoy`** | **`yes`** / **4** / **0** | `hillo...........SRVMEM::tok_a9bd82d091d5d37etok_6d6ecbe54f5f762b` (64B) |
| ③ 조회 | `unpatched` | 200 | `target` | `no` / 0 / 0 | `{"requests":3,"token":"tok_8aa31bd77f104c99"}` (45B) |
| ③ 조회 | `patched` | 200 | `target` | `no` / 0 / 0 | `{"requests":2,"token":"tok_8aa31bd77f104c99"}` (45B) |
| ③ 조회 | `honeypatched` | 200 | **`decoy`** | `no` / 0 / 0 | `{"requests":3,"token":"tok_8aa31bd77f104c99"}` (45B) |

표 1의 ② 응답 앞 16바이트가 `hillo...........`라는 점이 단순 라우팅과 세션 포크의 차이를 드러낸다. ① 요청에서 `target`의 세션 버퍼에 기록된 `hello` 위에 ② 요청의 `hi`가 덮어씌워졌기 때문에, 미끼가 동일한 앞 16바이트를 내보내려면 포크 시점에 `target`의 세션 버퍼를 그대로 복원해야 한다. ③ 요청에서도 `patched`는 ②를 거부해 `requests=2`로 남는 반면, `honeypatched`는 미끼로 옮겨 간 뒤에도 `requests=3`과 공격자 본인 토큰(`tok_8aa31bd77f104c99`)을 `unpatched`와 바이트 단위로 동일하게 유지한다. 한편 ② 요청에서 `honeypatched`의 실제 비밀 노출(`leaked`)은 0이고, `H1`·`H2` 자리에는 같은 길이와 접두어(`tok_`)를 가진 결정적 가짜 값이 채워진다.

---

## 2. 구현과 설계

### 2.1 저장소 구조와 모듈 경계

14주차 구조 정리(`SPEC` v1.6)에서 실제 시뮬레이터 패키지를 [src/hpsim/](../src/hpsim/)으로 옮기고, 루트의 [hpsim/__init__.py](../hpsim/__init__.py)가 `__path__`를 `src/hpsim`으로 연결해 별도 설치 없이 `python -m hpsim.cli` 실행을 유지하게 했다. 고정 입력 3종(`normal`, `attack`, `boundary`)은 [cases/fixed/](../cases/fixed/)에, 12주차 해제 메모리 사례 2종과 13주차 추가 사례 20종은 [cases/extra/](../cases/extra/)에 분리했다. 25개 JSON의 이전·신규 경로와 SHA-256 해시는 [docs/week14/MIGRATION.json](../docs/week14/MIGRATION.json)에 기록했으며 모든 파일의 바이트가 원형 그대로 보존됐다.

**표 2. `src/hpsim/` 모듈 구성과 책임** (출처: [docs/SPEC.md](../docs/SPEC.md) 3·3.1절, `src/hpsim/*.py` 실제 코드)

| 모듈 | 줄 수 | 핵심 역할 및 공개 인터페이스 | 허용 내부 import |
|---|---:|---|---|
| `config.py` | 13 | 상수(`SEED`, `BUF_SIZE=16`, `MAX_BODY=4096`, 타임아웃, 고정 본문) | 없음 |
| `proc.py` | 98 | `spawn`, `stop`, `announce_ready`, `exit_when_parent_dies` 공용 프로세스 수명 관리 | `config` |
| `memory.py` | 174 | `Record`, `Heap`, `Session`, `view`, `redact`, `to_snapshot`, `from_snapshot` | `config` |
| `honeypatch.py` | 112 | `ServerState`, `hp_init`, `checkpoint`, `terminate`, `restore`, `hp_fork`, `hp_skip` | `config`, `memory` |
| `server.py` | 230 | `ThreadingHTTPServer` 기반 `target`/`decoy` 백엔드 및 `/heartbeat`, `/session`, `/_hp/*` | `config`, `memory`, `honeypatch`, `proc` |
| `pool.py` | 120 | `Decoy`, `Pool`(`acquire`, `release`, `_recycle`, `status`, `close`) | `config`, `proc` |
| `proxy.py` | 586 | 공개·제어 포트, 연결별 업스트림 라우팅, 포크 조율, 이벤트 로그, 타임아웃·502 처리 | `config`, `proc`, `pool` |
| `runner.py` | 341 | 시나리오 순차 실행, `close`/`sleep`/`wait_pool`, 기대값·`leaked` 판정 | `config`, `proc`, `memory` |
| `report.py` / `cli.py` | 127 / 181 | 비교표·JSON 출력, `run`·`suite`·`compare`·`bench` 하위 명령 | 서로 및 위 모듈 |

런타임은 Python 표준 라이브러리만 사용하며 외부 패키지는 테스트 전용 `pytest`로 격리했다. 문법은 macOS 기본 Python 3.9 호환을 기준으로 작성했고(`Optional`/`Union` 사용), 실제 14주차 본측정은 Windows Python 3.14.3과 macOS Python 3.13.13에서 수행했다([docs/SPEC.md](../docs/SPEC.md) 2·2.1절). Windows와 macOS에서 동일한 동작을 얻기 위해 모든 바인드와 접속을 `127.0.0.1`과 자동 포트 `0`으로 고정하고, 파일 입출력은 UTF-8·LF, 콘솔 출력은 ASCII만 사용하며, 자식 프로세스 종료는 시그널 대신 `stdin` 파이프 EOF 감시 데몬 스레드(`os._exit(0)`)로 통일했다.

### 2.2 메모리 모델, 포크 경로, 풀 수명 주기

그림 1은 프로세스 계층, 메모리 뷰 배치, 그리고 `honeypatched` 모드에서 공격 요청이 처리되는 전체 흐름을 나타낸다.

![그림 1. 프로세스 구성과 honeypatched 세션 포크 경로](figures/fig1_architecture.svg)

*그림 1. `honeypatch-sim`의 프로세스 구성, `honeypatched` 세션 포크 6단계 경로, 그리고 `view(buf, heap)` 바이트 배치. 단위: 바이트(오프셋), 출처: [docs/SPEC.md](../docs/SPEC.md) 5·6·7·8·9절, [src/hpsim/honeypatch.py](../src/hpsim/honeypatch.py), [src/hpsim/proxy.py](../src/hpsim/proxy.py), 그림 소스: [report/make_figures.py](make_figures.py).*

`memory.py`는 세션별 16바이트 버퍼 뒤에 서버 힙의 `Record` 목록을 이어 붙인 바이트열을 메모리 뷰 `view(buf, heap)`로 정의한다. 초기 힙은 `H0`(배너, 8B), `H1`(alice 토큰, 20B), `H2`(bob 토큰, 20B), `H3`(해제된 carol 토큰, `freed=True`, 20B), `H4`(admin API 키, 24B)의 92바이트이며, 새 연결 `conn_id`가 생성될 때마다 `S:<conn_id>`(20B)가 끝에 추가된다. 연결이 닫혀도 레코드는 삭제하지 않고 `freed=True`로 표시해 해제 메모리 잔존 상황을 모사한다.

`redact(heap, attacker_conn_id, policy)`는 원본 힙을 복사해 `sensitive=True`이면서 소유자가 공격자 자신이 아닌 레코드를 `fake_value(id, value)`로 바꾼다. 기본 정책 `on`은 `freed=True` 레코드(`H3` 및 종료된 세션의 `S:*`)까지 모두 치환하고, `nofreed`는 `freed=True`를 제외하며, `off`는 아무것도 바꾸지 않는다. 공격자 본인의 세션 토큰(`S:<attacker>`)은 세 정책 모두에서 보존된다.

`server.py`의 `/heartbeat` 처리기는 패치 지점 이전까지 세션 버퍼와 힙을 일절 변경하지 않는 멱등성 불변식을 지킨다([docs/SPEC.md](../docs/SPEC.md) 7.3절). 공격 입력(`len > len(payload_bytes)`)이 감지되면 `honeypatch.py`의 `hp_fork`가 `ServerState.lock`을 잡지 않은 상태에서 다음 순서로 동작한다.

1. 프록시 제어 포트에 `POST /fork/acquire`를 보내 미끼 슬롯을 예약한다. 풀이 비어 있으면 즉시 반환해 원래 패치 거부(`400`)로 복귀한다.
2. `checkpoint()` 안에서 락을 잠시 잡아 `redact`된 힙과 공격자 세션 하나를 JSON 스냅샷으로 직렬화한다. 실제 비밀은 `redact=on`일 때 `target` 프로세스 밖으로 나가지 않는다.
3. 제어 포트에 `POST /fork/restore`를 보내 예약된 미끼의 `/_hp/restore`로 스냅샷을 원자적으로 적재한다.
4. 복원이 성공한 뒤 `terminate()`로 `target`에서 공격자 세션을 제거(`S:<conn_id>`는 `freed=True`)하고 `SessionForked` 예외를 발생시켜 `204` + `X-HP-Forked: 1` 내부 표식을 반환한다.
5. `proxy.py`는 이 표식을 받으면 해당 클라이언트 연결의 업스트림을 예약된 미끼로 전환하고, 같은 요청을 미끼에 재전송(replay)한다. 미끼는 `context=="decoy"`이므로 `hp_fork`가 즉시 반환되고 `hp_skip`이 거부 블록을 건너뛰어 취약 코드 경로로 200 응답을 생성한다.
6. 프록시는 어떤 모드·백엔드에서도 `Server: hp-sim`, `Date`, `Content-Type`, `Content-Length` 네 개 헤더만 클라이언트에 전달하고 `X-HP-*` 헤더는 제거한다([tests/test_indistinguishable.py](../tests/test_indistinguishable.py)).

`pool.py`의 미끼 슬롯은 `available → running → recycling → available` 순서로만 전이한다. 연결 종료, 유휴 타임아웃(`IDLE_TIMEOUT=5.0s`), 미끼 장애(`502 bad gateway\n` 후 종료), 최대 점유 시간 초과(`SESSION_TIMEOUT=30.0s`)의 네 조건 중 하나가 발생하면 프록시가 `release(decoy)`를 호출한다. `release`는 락 안에서 상태를 `recycling`으로 바꾸고 즉시 반환하며, 데몬 스레드 `_recycle`이 기존 프로세스를 종료(`proc.stop`)한 뒤 같은 이름(`decoy-1` 등)의 새 프로세스를 띄워 `READY`를 확인하면 슬롯을 교체해 `available`로 되돌린다.

### 2.3 원논문 구성 요소의 대체와 설계 이유

**표 3. 원논문 구성 요소와 `honeypatch-sim` 구현 대체 대응** (출처: [docs/SPEC.md](../docs/SPEC.md) 1·5·7·8·9·13절, [docs/report_context/REPORT_BRIEF.md](../docs/report_context/REPORT_BRIEF.md) 5절)

| 원논문 요소 | 시뮬레이터 대체 구현 | 대체 이유 | 동작·검증 영향 |
|---|---|---|---|
| CRIU 프로세스 체크포인트·복원 | 요청 경계 JSON 스냅샷 직렬화·복원 + 요청 재전송(replay) | Linux 커널·CRIU 의존성 제거, Windows·macOS 공통 실행 | 임의 실행 지점의 전체 메모리·스레드 복원이 아님. 멱등성 불변식으로 요청 단위 결과만 일치 |
| LXC 컨테이너 풀 | 동일 호스트의 로컬 Python 자식 프로세스 풀 | 권한·컨테이너 런타임 없이 무설치 실행 | 커널·파일시스템 격리와 탈출 방어를 검증하지 않음 |
| TCP 연결 재배치(TCP repair) | HTTP 리버스 프록시가 클라이언트 소켓을 유지한 채 업스트림 교체 | 전송 계층 소켓 마이그레이션 대신 표준 라이브러리 구현 | 프록시가 HTTP를 해석·재전송하므로 전송 계층 프록시와 경로·지연 구조가 다름 |
| 구조체·해제 메모리 redaction(4.1절) | `Heap`의 등록 `Record` 단위 치환(`freed=True` 포함) | 실제 힙 할당자 없이 해제 메모리 잔존을 결정적으로 재현 | 레코드로 등록되지 않은 사본(로그 등)은 모델 밖 |
| 무작위 가짜 값 생성(4.1절) | 공개 `SEED` 기반 SHA-256 결정적 가짜 값 | Windows·macOS 및 팀원 간 바이트 단위 출력 비교(`SAME`) | 시드를 알면 가짜 값을 사전 계산할 수 있음(`C02 SCOPE`) |
| 패치 차단 시 조용한 폐기(Listing 1) | `400`과 `heartbeat rejected\n` 반환 | 공격자가 패치 적용을 알아채는 차이를 출력 표로 명시 | `patched`와 `honeypatched`의 가시적 차이를 부각하는 교육용 선택 |
| 체크포인트 직후 target 세션 종료(Fig. 3) | 미끼 복원 성공 확인 후 `target` 세션 종료 | 복원 실패 시 원래 패치(`400`)로 안전하게 복귀하기 위함 | 복원 실패 시 세션 상태가 손실되지 않음 |

---

## 3. AI 활용 과정과 어려웠던 점

### 3.1 AI 작성, 에이전트 실행, 사람 직접 확인의 구분

프로젝트 전반에서 코드·실험기·문서 초안 작성과 명령 실행에 LLM 기반 도구를 사용했고, 명세 15절 8번 규칙에 따라 각 단계에서 누가 작성·실행·확인했는지 기록으로 분리했다([docs/report_context/A.md](../docs/report_context/A.md)~[D.md](../docs/report_context/D.md), [results/week14/cross_os/README.md](../results/week14/cross_os/README.md)). 에이전트가 실행한 명령을 사람의 직접 실행으로 기재하지 않았으며, 확인 기록이 없는 항목은 미기록으로 남겼다.

**표 4. 14주차 실험·검증·보고서 단계별 수행 주체 구분** (출처: [A.md](../docs/report_context/A.md), [B.md](../docs/report_context/B.md), [C.md](../docs/report_context/C.md), [D.md](../docs/report_context/D.md), [cross_os/README.md](../results/week14/cross_os/README.md))

| 영역 | AI 작성(도구) | 에이전트 실행 | 사람 직접 확인(기록 범위 한정) |
|---|---|---|---|
| A (E1 도구·기대값) | ChatGPT가 `e1_redaction.py`, `expected/e1.json`, `A.md` 초안 작성 | Linux 로컬 ZIP 예비 실행(27/27) 및 단위 테스트 31개 | A 담당자가 2026-12-03 WSL Ubuntu(Python 3.12.3)에서 E1 예비실험 27회 직접 실행(양 OS 본측정과 별개) |
| B (E2·E4 초기 pilot) | Codex가 초기 `e2_pool.py`, `e4_recycle.py`, `_pool_fixture.py`, `B.md` 작성 | Windows Python 3.12.14에서 직접 풀·테스트 백엔드 pilot 실행 | 미기록 |
| C (원문 검토·PR #14·Mac 본측정) | Claude Code(Claude Opus 5.5)가 원문 발췌, PR #14 수정, `macos/NOTES.md`·`C.md` 작성 | 2026-12-03 17:59~18:03 KST Mac 새 clone에서 회귀·E1~E4 본측정 및 `validation.json` 생성 | C 담당자가 원문 해당 절·7개 인용 쪽수 직접 대조(12-03 16:54 KST), Mac E2 pilot 1회 직접 실행(16:58 KST, 저장소 밖), `macos/NOTES.md` 수치와 raw 직접 대조(18:10 KST) |
| D (구조·E3·동결·Windows 본측정·취합) | Codex가 구조 전환, `e3_latency.py`, 동결 검사, `windows/NOTES.md`, `cross_os/` 작성 | 2026-12-03 17:20~17:24 KST Windows 새 clone에서 회귀·E1~E4 본측정, 12-05 양 OS 취합·`verification.json` 작성 | Windows 본측정·취합의 사람 직접 확인 미기록 |
| 최종보고서 PDF | Antigravity(`neon`)가 `make_figures.py`, `final_report.md`, `build_report.py`, `BUILD.md`, `REVIEW.md` 작성 | 원자료 해시·통계 재검증, PDF 빌드·전 페이지 PNG 시각 검토, 새 clone 재현 검증 | 본 PDF 작성 단계의 별도 사람 검토는 제출 전 사용자 확인 대상 |

### 3.2 구체적 확인·수정 사례와 시행착오

1. **명세 바이트 오프셋 오류 정정(C02, `SPEC` v1.5.1).** 초기 명세 11.4절은 C02에서 `fake_value("H1", ...)`가 나타나는 응답 위치를 `64~83`바이트로 적어 두었다. A가 13주차에 [tests/test_cx_memory.py](../tests/test_cx_memory.py)를 검증하면서 `64~83`은 해제 메모리 `H3` 구간이고 `H1`은 `buf(16B) + H0(8B)` 직후인 `24~43`바이트임을 확인해 명세·테스트·반례 기록을 모두 정정했다([docs/SPEC.md](../docs/SPEC.md) 변경 이력 v1.5.1, [results/counterexamples.md](../results/counterexamples.md)).
2. **E2·E4 실험기의 실제 프록시·공격 입력 전환(PR #14).** B가 작성한 초기 E2·E4 pilot은 풀 API를 직접 부르거나 정상 `GET` 요청만 넘기는 테스트 백엔드(`experiments/_pool_fixture.py`)를 사용해 `PROTOCOL.md`의 "실제 프록시·공격 연결 유지" 조건과 맞지 않았고, 첫 통합 실행에서는 연결 종료 요청의 `conn_id`를 HTTP 헤더에서 찾는 버그가 드러났다([docs/report_context/B.md](../docs/report_context/B.md)). B의 동의를 얻어 C가 PR #14(`4769b73`)에서 실제 `hpsim.proxy` 자식 프로세스와 `cases/fixed/attack.json` ② 요청을 사용하도록 고치고 `--phase main`을 열었다. 프록시가 별도 프로세스라 기존 미끼 프로세스 종료를 직접 추적할 수 없는 제약은, 타이머 종료 직후 새 공격 연결이 같은 슬롯에 배정되는지(`replacement_serves`) 확인하는 방식으로 보완했다.
3. **동결 선언 커밋 순환 문제 해결(PR #15).** 측정 코드 커밋(`300f0fb`)을 확정한 뒤 `FREEZE.md`를 `READY`로 바꾸면, 막상 `300f0fb`를 체크아웃했을 때 작업 트리의 `FREEZE.md`가 `WAITING`으로 남아 `main` 실행이 스스로 차단되는 문제가 생겼다([docs/report_context/D.md](../docs/report_context/D.md)). 이를 해결하기 위해 실험 규칙이나 변수는 건드리지 않고, 공통 헬퍼(`experiments/_common.py`)가 `origin/main`의 커밋된 `FREEZE.md`를 읽어 실행 `HEAD`와 `COMMIT`·`PROTOCOL_COMMIT` 전체 해시 일치, 그리고 선언 커밋이 실행 커밋의 후손인지 검증하도록 수정했다(PR #15, `300f0fb`·`b7a2650`).
4. **13주차 미구현 반례 수정과 실행 오류 기록.** 13주차 수정 전 실행(`bfba290`, [results/before/NOTES.md](../results/before/NOTES.md))에서 `GET /pool` 404, 미끼 재생성 미구현, 점유 시간 미검사, 종료 직후 `hpsim` 프로세스 4개 잔류가 드러났다. B(`f9d20df`)와 C(`4636477`)가 재생성·`/pool`·점유 시간 검사·`/shutdown` 자식 종료 대기를 반영해 20종 전부를 통과시켰고 잔류 프로세스를 0개로 낮췄다. 단 `C14`(미끼 강제 종료 시 `502`)는 수정 전 실행 로그가 남아 있지 않아 전후 실측 비교에서 제외했다. 또한 14주차 Mac 본측정 중 18:01:22 KST에 셸 인용 오류로 종료 코드 2가 한 번 발생했는데, 실험 코드 실행 전 실패였으므로 측정 시도에 넣지 않고 [results/week14/macos/execution/execution.json](../results/week14/macos/execution/execution.json)과 [macos/NOTES.md](../results/week14/macos/NOTES.md)에 사실 그대로 보존했다.

---

## 4. 테스트와 실험 결과

### 4.1 회귀 검증과 양 OS 결정적 일치

동결 커밋 `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`를 Windows 11(AMD Ryzen 7 5800H, Python 3.14.3)과 macOS 26.6.2(Apple M4 Pro, Python 3.13.13)에서 각각 새 전체 clone의 detached checkout으로 실행했다.

**표 5. 동결 커밋(`300f0fb`) 양 OS 회귀 검증 및 결정적 실험 요약** (단위: 건/초, 예열 없음, 실패 0, 출처: [results/week14/cross_os/README.md](../results/week14/cross_os/README.md), [verification.json](../results/week14/cross_os/verification.json))

| 검증 항목 | Windows (`3.14.3`) | macOS (`3.13.13`) | 양 OS 대조 및 비고 |
|---|---|---|---|
| `pytest -q -p no:cacheprovider` | 114 passed (71.83s) | 114 passed (28.19s) | 테스트 수: 13주차 105 → E3 도구 +4(109) → 동결 검사 +5(114) |
| `demo.py` (5종: 고정 3 + 해제 메모리 2) | 27/27, `ALL PASS` | 27/27, `ALL PASS` | `cli compare` 결과 `SAME` (`ms` 열 제외) |
| `suite cases/extra` (22종) | 156/156, `ALL PASS` | 156/156, `ALL PASS` | `cli compare` 결과 `SAME` (`ms` 열 제외). 13주차 20종 144판정에서 `freed_session` 2종 이동으로 +12판정 |
| E1 (`redact` 9조건 × 3회) | 27/27 (요청 54건 일치) | 27/27 (요청 54건 일치) | `summary.csv` 완전 동일(LF 정규화 기준) |
| E2 (`pool` 3조건 × 3회) | 9/9 (연결 27건 일치) | 9/9 (연결 27건 일치) | `summary.csv` 완전 동일(LF 정규화 기준) |
| 종료 직후 잔류 `hpsim` 프로세스 | 0개 | 0개 | 양 OS 측정 전후 모두 0개 확인 |

테스트 수 증가(105 → 109 → 114)는 실험기와 동결 검증 단위 테스트가 추가된 결과이며 보안 방어력 향상을 뜻하지 않는다. 추가 시나리오 수 변화(20종 144판정 → 22종 156판정) 역시 12주차 `freed_session` 2종을 `cases/extra/`로 이동한 경로 정리의 결과이며 25개 JSON 바이트는 [MIGRATION.json](../docs/week14/MIGRATION.json)으로 동일성을 확인했다.

### 4.2 13주차 수정 전후 비교 및 최종 반례 21항목

13주차 반례 탐색에서 `BUG`로 확인된 항목의 수정 전(`bfba290`)과 수정 후(`638e4e4`) 변화는 표 6과 같으며, 21개 전체 반례의 최종 분류와 근거는 표 7에 정리했다. 14주차에 수정 전 코드를 다시 실행하지 않았고 13주차 원기록([results/counterexamples.md](../results/counterexamples.md), [results/before/NOTES.md](../results/before/NOTES.md), [results/after/NOTES.md](../results/after/NOTES.md))을 그대로 연결했다.

**표 6. 13주차 구현 오류(`BUG`) 수정 전후 비교** (출처: [results/counterexamples.md](../results/counterexamples.md), [results/before/NOTES.md](../results/before/NOTES.md), [results/after/NOTES.md](../results/after/NOTES.md))

| 번호 | 대상 시나리오·검증 | 수정 전(`bfba290`) | 수정 후(`638e4e4`) | 반영 커밋·수정 내용 |
|---|---|---|---|---|
| C11 | `pool_exhaust.json` | 0/9 FAIL (`GET /pool` 404) | 9/9 PASS | B `f9d20df`(재생성), C `4636477`(`GET /pool`). 점유 중 400은 용량 `SCOPE` 유지 |
| C12 | `pool_regen.json` | 0/6 FAIL (`GET /pool` 404, 재생성 미구현) | 6/6 PASS | B `f9d20df`, C `4636477` |
| C14 | `test_cx_proxy.py::test_c14_*` | **미실행(수정 전 로그 없음)** | 테스트 통과 | C `4636477`(502 반환·종료). 수정 전 로그 부재로 전후 실측 개선 주장 제외 |
| C15 | `idle_timeout.json` | 0/6 FAIL (`wait_pool` 단계 실패) | 6/6 PASS | B `f9d20df`, C `4636477` |
| C16 | `session_timeout.json` | 5/6 FAIL (점유 시간 초과 후 계속 응답) | 6/6 PASS | C `4636477`(점유 시간 초과 시 연결 종료) |
| C20 | Windows 종료 직후 `hpsim` 프로세스 | 4개 잔류 (1~2초 뒤 자연 종료) | 0개 (C20 테스트 통과) | C `4636477`(`/shutdown` 자식 정리 대기), B `f9d20df` |

**표 7. 최종 반례 21항목(`C01`~`C21`) 분류 및 근거** (출처: [docs/report_context/COUNTEREXAMPLES_FINAL.md](../docs/report_context/COUNTEREXAMPLES_FINAL.md), [results/counterexamples.md](../results/counterexamples.md), [docs/report_context/C.md](../docs/report_context/C.md))

| ID | 현재 입력·검증 경로 | 최종 분류 | 요약 및 해석 범위 |
|---|---|---|---|
| C01 | `cases/extra/freed_session_nofreed.json` | 반례 없음 | `nofreed`의 노출(2건)은 해제 메모리 제외 정책의 의도된 결과. 기본값 `on`은 노출 0 |
| C02 | `tests/test_cx_memory.py::test_fake_value_predictable` | `SCOPE` | 공개 고정 시드로 H1 자리(`24~43`B) 가짜 값 사전 계산 가능. 실제 판별 성공률 미측정 |
| C03 | `cases/extra/repeat_attack_two_conns.json` | 반례 없음 | 두 연결 모두 decoy, 바이트 동일 응답, 노출 0 (6/6) |
| C04 | `cases/extra/own_token.json` | 반례 없음 | 128B, 치환 4, 노출 0, 자기 토큰(`108~127`B) 보존 (3/3) |
| C05 | `cases/extra/unicode_payload.json` | 반례 없음 | UTF-8 6바이트 기준 검사 통과, 오탐 포크 없음 (3/3) |
| C06 | `cases/extra/boundary_plus1.json` | 반례 없음 | 최소 위반 `len=6`에서 정상 포크 및 치환 (3/3) |
| C07 | `cases/extra/len_zero_and_full.json` | 반례 없음 | `len=0`·`len=16` 경계에서 포크 없음 (6/6) |
| C08 | `cases/extra/bad_input.json` | 반례 없음 | 비정상 JSON·음수·실수·길이 초과 등 8종 모두 400 (24/24) |
| C09 | `cases/extra/internal_path.json`, `internal_path_variants.json` | 반례 없음 | 인코딩·대소문자·슬래시 변형 내부 경로 모두 404 (3/3, 15/15) |
| C10 | `cases/extra/attack_then_normal.json` | 반례 없음 | 포크 이후 정상 요청도 미끼가 일관 응답 (6/6) |
| C11 | `cases/extra/pool_exhaust.json` | `BUG`(수정 완료) + `SCOPE` | `/pool`·재생성 미구현 `BUG` 해결(9/9). 풀 점유 중 400 복귀는 용량 `SCOPE` |
| C12 | `cases/extra/pool_regen.json` | `BUG`(수정 완료) | 재생성·`/pool` 반영 후 6/6 통과 |
| C13 | `cases/extra/pool_zero.json` | 반례 없음 | `pool=0`에서 `patched`와 동일 응답, `pool_exhausted` (9/9) |
| C14 | `tests/test_cx_proxy.py::test_c14_*` | 수정 전 미확인, 수정 후 충족 | 미끼 강제 종료 시 502·종료 테스트 통과. 수정 전 로그 없음 |
| C15 | `cases/extra/idle_timeout.json` | `BUG`(수정 완료) | 유휴 타임아웃 뒤 연결 끊김·미끼 복귀 6/6 통과 |
| C16 | `cases/extra/session_timeout.json` | `BUG`(수정 완료) | 점유 시간 초과 뒤 연결 끊김·반납 6/6 통과 |
| C17 | `cases/extra/multi_attack.json`, `concurrent.json` | 반례 없음 | 연속 공격·정상 동시 연결 격리 기대 일치 (6/6, 12/12) |
| C18 | `cases/extra/reconnect_escape.json` | `PAPER` | 포크 뒤 새 연결은 `target` 배정(6/6). 원문 3절·4.2절 연결 단위 설계에서 도출(`C.md` 기록 근거, 원문이 한계로 명시한 것은 아님) |
| C19 | `experiments/e3_latency.py`, `attack.json` ② | `PAPER` 범주 + 구현 관찰 | 타이밍 채널 범주는 원문 2.2절·7절(`C.md` 기록 근거). 크기·원인은 로컬 구현 경로 관찰이며 기여 분해·판별 성공률 미측정 |
| C20 | Windows 종료 직후 `hpsim` 프로세스 수 | `BUG`(수정 완료) | 수정 전 4개 잔류 → 수정 후 0개, C20 테스트 통과 |
| C21 | `cases/extra/redact_off.json`, `leak_freed.json` | 반례 없음 | `off`·`nofreed` 정책에 따른 의도된 노출 기대 일치 (9/9, 3/3) |

### 4.3 E1(치환 정책) 및 E2(미끼 풀 크기) 본측정

E1과 E2는 동결 커밋 `300f0fb`에서 양 OS 모두 조건별 3회씩 실행했고 예열은 두지 않았다. 실패는 0회이며, Windows와 macOS의 `summary.csv`가 바이트(LF 기준) 단위로 완전히 일치했다.

**표 8. E1 본측정: `redact` 정책별 공격 요청 1회 `leaked` / `redacted`** (단위: 레코드 수, `honeypatched`·`pool=2`, 9조건 × 3회 = 27/27, 예열 없음, 실패 0, 양 OS 동일, 출처: [windows/e1/summary.csv](../results/week14/windows/e1/summary.csv), [macos/e1/summary.csv](../results/week14/macos/e1/summary.csv), [experiments/expected/e1.json](../experiments/expected/e1.json))

| 입력 시나리오(공격 요청) | 읽기 길이 | `on` (`leaked`/`redacted`) | `nofreed` (`leaked`/`redacted`) | `off` (`leaked`/`redacted`) | 상태 / 처리 주체 |
|---|---:|---:|---:|---:|---|
| `attack.json` 요청 ② | 64B | 0 / 4 | 0 / 3 | 2 / 0 | 200 / `decoy` |
| `freed_session.json` 요청 ② | 148B | 0 / 5 | 2 / 3 | 5 / 0 | 200 / `decoy` |
| `leak_freed.json` 요청 ① | 84B | 0 / 4 | 1 / 3 | 3 / 0 | 200 / `decoy` |

표 8에서 `redacted`는 응답에 드러난 가짜 토큰 수가 아니라 스냅샷에서 치환한 민감 레코드 전체 개수이다. 따라서 `attack.json` ②는 64바이트까지만 읽어 응답에 `H1`·`H2` 두 개만 포함되더라도 스냅샷의 `H1`~`H4` 네 레코드가 모두 바뀌어 `redacted=4`가 된다. `leaked`는 자기 세션 토큰을 제외한 다른 사용자의 등록된 실제 비밀 수이다. `on`에서는 해제된 정적 레코드 `H3`와 종료된 세션 토큰 `S:c1`까지 치환해 세 입력 모두 `leaked=0`을 기록했다. 반면 `nofreed`는 `H3`와 `S:c1`을 건너뛰므로 84바이트 이상 읽는 `leak_freed`(1건)와 `freed_session`(2건)에서 실제 비밀이 노출됐고, `off`는 치환을 전혀 하지 않아 읽기 범위에 걸린 실제 비밀이 모두 노출됐다. `off`와 `nofreed`의 노출은 각 정책의 사전 기대값과 일치한 결과이며, 모든 설정에서 노출이 0이라는 뜻으로 해석하지 않는다.

**표 9. E2 본측정: `pool` 크기별 동시 공격 연결 3개 처리 결과** (단위: 연결 수, `honeypatched`·`redact=on`·`attack.json` ②, 3조건 × 3회 = 9/9, 예열 없음, 실패 0, 양 OS 동일, 출처: [windows/e2/summary.csv](../results/week14/windows/e2/summary.csv), [macos/e2/summary.csv](../results/week14/macos/e2/summary.csv), [experiments/expected/e2.json](../experiments/expected/e2.json))

| 조건 | 시도(성공/실패) | 미끼 배정 (`200`, `fork_result=ok`) | 거부 복귀 (`400`, `pool_exhausted`) | `leaked` |
|---|---:|---:|---:|---:|
| `pool=0` | 3 (3/0) | 0 | 3 | 0 |
| `pool=1` | 3 (3/0) | 1 | 2 | 0 |
| `pool=2` | 3 (3/0) | 2 | 1 | 0 |

그림 2는 양 OS에서 동일하게 관측된 E1과 E2의 결정적 결과를 `summary.csv`에서 직접 그린 것이다. E2는 세 공격 연결을 동시에 유지한 상태에서 풀 크기만큼만 미끼가 배정되고 초과 연결은 즉시 `400`(`pool_exhausted`)으로 복귀함을 보여 준다. 모든 연결에서 `leaked=0`이 유지되어 보안 실패는 일어나지 않지만, 풀이 차면 `400` 응답으로 패치 존재가 노출된다. 이는 작은 풀을 선택한 용량 제약(`SCOPE`)이며 13주차에 수정한 `/pool`·재생성 미구현(`BUG`)과는 구분된다.

![그림 2. E1 치환 정책 및 E2 미끼 풀 크기 본측정 결과](figures/fig2_e1_e2.svg)

*그림 2. (a) E1 정책별 공격 요청 1회의 `leaked`/`redacted` 건수(각 3회 반복, 실패 0), (b) E2 `pool` 크기별 공격 연결 3개의 미끼 배정/400 거부 건수(각 3회 반복, 실패 0). 양 OS 동일, 원자료: [windows/e1/summary.csv](../results/week14/windows/e1/summary.csv), [macos/e1/summary.csv](../results/week14/macos/e1/summary.csv), [windows/e2/summary.csv](../results/week14/windows/e2/summary.csv), [macos/e2/summary.csv](../results/week14/macos/e2/summary.csv), 그림 소스: [report/make_figures.py](make_figures.py).*

### 4.4 E3(응답 시간) 및 E4(슬롯 재생성 시간) 본측정

E3와 E4는 사전 프로토콜([docs/week14/PROTOCOL.md](../docs/week14/PROTOCOL.md))에 따라 조건별 예열 3회와 본측정 30회를 순차 실행했다. 예열 표본은 원자료(E3 각 OS 99개, E4 각 OS 33개)에 모두 보존하고 집계에서만 제외했다. 예열과 본측정 모두 실패 0회이며, 느린 값을 사후에 제거하거나 다른 표본으로 대체하지 않았다. 13주차 `results/bench/`와 14주차 `pilot/`·`readiness/` 수치는 본 표에 섞지 않았다.

**표 10. E3·E4 양 OS 본측정 시간 요약** (단위: ms, 각 조건 예열 3회 제외·보존 + 본측정 30회, 실패 0, 표본 표준편차 분모 n-1, IQR = Q3 - Q1, 출처: [results/week14/cross_os/README.md](../results/week14/cross_os/README.md), 양 OS `e3/raw.json`·`e3/summary.csv`·`e4/raw.json`·`e4/summary.csv`)

| OS (환경) | 실험·조건 | 성공/시도 | 중앙값(ms) | 표준편차(ms) | 최소~최대(ms) | Q1 / Q3 (ms) | IQR(ms) |
|---|---|---:|---:|---:|---:|---:|---:|
| Windows 11 (`3.14.3`) | E3 `unpatched` | 30/30 | 13.307 | 8.562 | 2.171~26.953 | 2.482 / 16.783 | 14.301 |
| Windows 11 (`3.14.3`) | E3 `patched` | 30/30 | 13.190 | 7.887 | 1.998~26.910 | 2.590 / 16.059 | 13.469 |
| Windows 11 (`3.14.3`) | E3 `honeypatched` | 30/30 | 34.290 | 17.648 | 9.600~74.383 | 21.553 / 44.929 | 23.376 |
| Windows 11 (`3.14.3`) | E4 `pool=1` | 30/30 | 375.837 | 20.217 | 333.094~446.262 | 366.977 / 387.575 | 20.598 |
| macOS 26.6.2 (`3.13.13`) | E3 `unpatched` | 30/30 | 0.496 | 0.051 | 0.417~0.648 | 0.459 / 0.525 | 0.067 |
| macOS 26.6.2 (`3.13.13`) | E3 `patched` | 30/30 | 0.504 | 0.068 | 0.441~0.835 | 0.488 / 0.531 | 0.044 |
| macOS 26.6.2 (`3.13.13`) | E3 `honeypatched` | 30/30 | 2.057 | 0.073 | 1.870~2.168 | 2.014 / 2.120 | 0.106 |
| macOS 26.6.2 (`3.13.13`) | E4 `pool=1` | 30/30 | 51.329 | 1.147 | 47.661~52.509 | 50.637 / 52.079 | 1.442 |

두 환경은 CPU, 운영체제, Python 버전이 다르고 백그라운드 프로세스 부하를 완전히 격리하지 않았으므로, 표 10과 그림 3·4의 수치는 OS 간 속도 우열이나 배수 경쟁으로 해석하지 않는다. 각 OS 내부의 모드 간 차이와 분포 형태만 따로 해석한다.

![그림 3. E3 공격 요청 응답 시간 분포 (Windows / macOS 분리 패널)](figures/fig3_e3_latency.svg)

*그림 3. E3(`attack.json` 요청 ② 시작~본문 수신) 응답 시간의 상자 수염 그림과 30개 개별 표본 분포. 단위: ms, mode별 예열 3회 제외·보존 + 본측정 30회, 실패 0, OS별 독립 x축. 원자료: [windows/e3/raw.json](../results/week14/windows/e3/raw.json), [macos/e3/raw.json](../results/week14/macos/e3/raw.json), 그림 소스: [report/make_figures.py](make_figures.py).*

E3의 측정 구간은 새 프록시 환경에서 `attack.json` ② 요청 시작부터 응답 본문 수신까지이다. Windows 패널(그림 3a)에서는 `unpatched`(중앙값 13.307 ms)와 `patched`(13.190 ms)가 모두 2~4 ms 구간(각 14건)과 13~27 ms 구간(각 16건)의 두 덩어리로 갈려 분포가 겹치며, `honeypatched`(중앙값 34.290 ms, IQR 23.376 ms)는 전반적으로 높은 구간으로 이동했다. Windows에서 나타난 두 덩어리 분포는 타이머 해상도나 스레드 스케줄링 영향으로 의심되지만 별도 검증을 하지 않은 추정이다. macOS 패널(그림 3b)에서는 `unpatched`(0.496 ms)와 `patched`(0.504 ms)의 분포가 0.417~0.835 ms 안에 겹쳐 있고, `honeypatched`(2.057 ms, 범위 1.870~2.168 ms)의 최솟값 1.870 ms가 다른 두 모드의 최댓값보다 크다. 즉 두 OS 모두에서 `honeypatched`가 `unpatched`·`patched`보다 더 큰 응답 시간을 보였다. 다만 제어 호출 2회, JSON 직렬화·치환, 미끼 재전송 각각의 지연 기여도는 분해 측정하지 않았고, 이 시간 차로 공격자가 미끼를 얼마나 정확히 판별하는지(판별 성공률)도 측정하지 않았다.

![그림 4. E4 미끼 슬롯 재생성 시간 분포 (Windows / macOS 분리 패널)](figures/fig4_e4_recycle.svg)

*그림 4. E4(`pool=1`, 연결 `close` 직전~같은 슬롯 `available` 첫 관측) 경과 시간의 상자 수염 그림과 30개 개별 표본 분포. 단위: ms, 예열 3회 제외·보존 + 본측정 30회, 실패 0, 10 ms 폴링 간격, OS별 독립 x축. 원자료: [windows/e4/raw.json](../results/week14/windows/e4/raw.json), [macos/e4/raw.json](../results/week14/macos/e4/raw.json), 그림 소스: [report/make_figures.py](make_figures.py).*

E4의 측정 구간은 `pool=1`에서 슬롯이 `running`임을 확인한 뒤 클라이언트 소켓을 닫기 직전(`perf_counter`)부터, 같은 이름의 슬롯(`decoy-1`)이 `GET /pool`에서 `available`로 처음 관측될 때까지이다. 매 시도마다 타이머 종료 직후 새 공격 연결이 같은 슬롯에 배정되는지(`replacement_serves`) 함께 검증했다. Windows에서는 중앙값 375.837 ms(IQR 20.598 ms, 범위 333.094~446.262 ms), macOS에서는 중앙값 51.329 ms(IQR 1.442 ms, 범위 47.661~52.509 ms)가 관측됐으며 시간 초과는 0건이었다. 이 측정값에는 소켓 종료 전달, 프록시의 `release` 호출, 기존 자식 프로세스 종료, 새 Python 프로세스 기동과 `READY` 수신, 그리고 10 ms 폴링 대기 지연이 모두 섞여 있다. 따라서 E4 수치는 순수 프로세스 기동 시간이나 원논문의 LXC 컨테이너 복원·재생성 시간이 아니다.

---

## 5. 원논문과의 차이 및 한계

표 11은 시뮬레이터 구현과 원논문 사이의 구조적 차이와 남은 한계, 그리고 확인된 근거와 개선 방향을 정리한 것이다. 원논문 절 번호와 인용 내용 중 이 보고서 작성에서 새로 원문을 열람하지 않은 항목은 C 담당자의 검토 기록([docs/report_context/C.md](../docs/report_context/C.md))에 근거한다.

**표 11. 원논문과의 차이, 남은 한계 및 개선 방향** (출처: [docs/SPEC.md](../docs/SPEC.md) 1·5·7·13절, [docs/report_context/C.md](../docs/report_context/C.md), [COUNTEREXAMPLES_FINAL.md](../docs/report_context/COUNTEREXAMPLES_FINAL.md), [REPORT_BRIEF.md](../docs/report_context/REPORT_BRIEF.md) 5절)

| 구분 | 구현 상태 및 원논문과의 차이 | 분류·근거 | 영향과 개선 방향 |
|---|---|---|---|
| 모델 메모리 | `Record` 목록으로 추상화해 등록된 민감 레코드(`H1`~`H4`, `S:*`)만 치환 | `SCOPE`, [SPEC.md](../docs/SPEC.md) 5·13절 | 로그·임시 버퍼 등에 남은 미등록 비밀 사본은 모델 밖. 실서비스 적용 시 메모리 스캔 범위와 구조체 메타데이터 확장 필요 |
| 공개 고정 시드 | `SEED="honeypatch-sim"`과 레코드 ID로 SHA-256 가짜 값을 결정적 생성 | `SCOPE`, `C02`, [test_cx_memory.py](../tests/test_cx_memory.py) | 시드를 아는 공격자는 응답 `24~43`B(`H1`)의 가짜 값을 사전 계산해 미끼를 추측할 수 있음(실제 판별 성공률 미측정). 배포마다 비공개 CSPRNG 시드 사용으로 보완 가능 |
| 로컬 프로세스·요청 경계 복원 | LXC·CRIU 대신 같은 호스트의 로컬 Python 프로세스와 요청 경계 JSON 상태 이전·재전송 사용 | `SCOPE`, [SPEC.md](../docs/SPEC.md) 1·7·13절 | 커널·파일시스템 격리나 컨테이너 탈출 방어, 요청 처리 도중 임의 시점 복원은 검증 대상 밖. 실제 배포는 컨테이너 격리와 프로세스 체크포인트 계층 필요 |
| HTTP 해석 프록시·재전송 | 전송 계층 프록시 대신 HTTP를 해석하고 `204 X-HP-Forked: 1` 수신 시 같은 요청을 미끼에 재전송 | `SCOPE`, [proxy.py](../src/hpsim/proxy.py) | 프로토콜이 HTTP로 제한되며 제어 호출 2회와 재전송 1회가 포크 경로 지연에 포함됨(요소별 기여 분해 미측정). 비HTTP 프로토콜 지원 시 전송 계층 포워딩 구조 필요 |
| 작은 미끼 풀 용량 | `pool=0/1/2` 고정 크기로 E2에서 풀 고갈 시 `400`(`pool_exhausted`) 반환 | 용량 `SCOPE` (`C11`, E2). `/pool`·재생성 미구현은 13주차 `BUG` 수정 완료 | 동시 공격 연결이 풀 크기를 넘으면 `400`으로 패치 사실이 드러남(`leaked=0` 유지). 동적 풀 확장, 대기 큐, 점유 제한 정책 조정으로 완화 가능 |
| 연결 단위 라우팅 | 공격 연결이 닫히고 새 연결로 접속하면 프록시가 `target`으로 라우팅 | `PAPER`, `C18`, [C.md](../docs/report_context/C.md)(원문 3절·4.2절 설계에서 도출) | 원논문이 이를 한계로 명시한 것은 아니나, 연결 단위 설계상 새 연결 이탈을 막지 못함. IP·세션 지문 기반 보조 추적은 정상 사용자 오탐 위험과 함께 검토 필요 |
| 타이밍 부채널 | 로컬 E3에서 `honeypatched` 응답 시간이 두 모드보다 큼(Win 34.29 vs 13.31 ms, Mac 2.06 vs 0.50 ms) | `PAPER` 범주(원문 2.2절·7절, [C.md](../docs/report_context/C.md)) + 구현상 관찰(`C19`, E3) | 원문 Apache 약 0.25초 지연은 CRIU·redaction 비용(6.2절)이며 본 구현 수치와 직접 비교 불가. 루프백에는 원문 7절의 네트워크 잡음이 없으나 OS 스케줄링 잡음은 존재(참고문헌 [24][25][49][58] 미열람). 판별 성공률·원인 분해는 미측정. 응답 패딩·고정 지연 삽입과 비동기 제어 경로 축소가 개선 후보 |

### 5.1 검증 범위 요약과 남은 확인 사항

본 보고서의 모든 실험 수치는 동결 커밋 `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`의 양 OS 원자료와 [results/week14/cross_os/verification.json](../results/week14/cross_os/verification.json)의 64개 SHA-256 해시 대조로 일치함을 확인했다. 다만 다음 네 가지는 이번 범위에서 확인하지 않았거나 별도 절차가 필요하다.

1. E3 응답 지연의 세부 요소(제어 호출, 직렬화·치환, 재전송)별 기여 분해와 공격자의 실제 미끼 판별 성공률은 측정하지 않았다.
2. Windows 본측정과 B 파트의 사람 직접 확인 기록은 남아 있지 않다(C의 원문·Mac 원자료 대조와 A의 WSL 예비실험만 사람 확인 기록 존재).
3. 원논문 7절의 완화 논거가 인용한 참고문헌 `[24]`, `[25]`, `[49]`, `[58]`은 원문을 직접 열람하지 않았다([docs/report_context/C.md](../docs/report_context/C.md)).
4. 본 보고서 PDF의 저장소 반영과 별개로, 팀장은 저장소 링크와 본인 개인 회고 PDF를, 팀원은 본인 개인 회고 PDF를 2026-12-07 23:59 KST까지 사이버캠퍼스에 제출해야 하며 개인 회고는 공개 저장소에 커밋하지 않는다([docs/week14/FINAL_REPORT_REQUIREMENTS.md](../docs/week14/FINAL_REPORT_REQUIREMENTS.md)).

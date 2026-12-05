# 14주차 B 파트 보고서 근거

현재 상태(2026-12-05): 실제 프록시 기반 E2·E4의 Windows·macOS 본측정을 모두 완료했다. 아래 초기 pilot과 본측정은 분리하며 최종 수치는 마지막 취합 절을 따른다.

## 맡은 범위와 실제 기여

- E2 미끼 풀 용량과 E4 슬롯 복귀 시간을 Windows에서 시험했다. 첫 pilot은 풀 API를 직접 호출했다. 후속 pilot은 정상 GET을 넘기는 [테스트 백엔드](../../experiments/_pool_fixture.py)와 실제 로컬 프록시·미끼 풀을 사용한다.
- 시험 도구는 [E2](../../experiments/e2_pool.py)와 [E4](../../experiments/e4_recycle.py)에 있다. [E2 사전 기대값](../../experiments/expected/e2.json)의 배정 건수는 `310a2ac12ac7f65bc383fe3ae3f3b7f15f23cdb2`, 통합 시험의 HTTP 상태와 프록시 이벤트 기대값은 `2fb6136`에 기록했다.

## 실행 기준과 환경

- 풀 API pilot은 `5f031a227aaf135b41e5337d593a3f98e29b7b5d`, 후속 통합 pilot의 정정본은 `f0faddf`에서 실행했다. 전체 해시는 각 실행 폴더의 `metadata.json`에 있다. [팀 프로토콜](../week14/PROTOCOL.md)의 기록 기준은 `ffa60055a1a3fa877811a2d3c97ee97d772596f9`다.
- Windows 10.0.26300 AMD64, Python 3.12.14에서 E2와 E4를 순차 실행했다. 아래는 재현용 명령이다. 실제 실행은 같은 버전의 Python 실행 파일을 직접 호출했다.

```text
python experiments/e2_pool.py --repeat 3 --out results/week14/pilot/B/e2/synthetic-proxy-windows-v2
python experiments/e4_recycle.py --warmup 3 --n 30 --out results/week14/pilot/B/e4/synthetic-proxy-windows-v2
```

## 사전 기대와 근거

- E2는 매회 새 풀에서 모의 클라이언트 세 개가 차례로 슬롯 배정을 요청하고, 세 번째 시도까지 먼저 배정받은 슬롯을 점유한다. 풀 크기 0, 1, 2에서 배정과 배정 불가 건수는 각각 0/3, 1/2, 2/1로 예상했다. 근거는 [명세 8절과 12절](../SPEC.md)이다.
- 후속 E2는 배정 성공 시 HTTP 200 및 `fork_result=ok`, 풀 고갈 시 HTTP 400 및 `fork_result=pool_exhausted`를 기대한다. 고갈 시 테스트 백엔드가 400을 선택하며 프록시를 통과한 클라이언트 응답과 프록시가 기록한 이벤트를 검사한다.
- 후속 E4는 슬롯 하나가 `running`임을 먼저 확인한다. 클라이언트 소켓을 닫기 직전부터 같은 이름의 슬롯이 GET `/pool`에서 `available`로 관측될 때까지 잰다. 폴링 간격은 0.01초, 제한 시간은 `config.READY_TIMEOUT` 20초다. 관측 직후 프록시의 연결 종료 이벤트, 기존 프로세스의 종료, 같은 슬롯의 새 프로세스를 확인한다.

## 실제 결과

- 풀 API pilot에서 E2는 풀 크기 0, 1, 2의 배정/배정 불가가 모든 반복에서 0/3, 1/2, 2/1이었다. E4는 예열 3회와 집계 30회 모두 성공했고 집계 중앙값은 1178.28ms였다. [E2 요약](../../results/week14/pilot/B/e2/direct-pool-windows/summary.csv) · [E4 요약](../../results/week14/pilot/B/e4/direct-pool-windows/summary.csv)
- 첫 통합 시험에서는 E2 테스트 백엔드가 연결 종료 요청의 JSON 본문에 있는 연결 ID를 HTTP 헤더에서 찾으면서 정리 예외가 발생했다. 정정본에서 본문을 읽도록 고치고, 모든 연결을 닫은 뒤 세션이 남지 않는지 확인을 추가했다. 첫 묶음은 진단 기록으로 보관했다. [E2 최초 실행](../../results/week14/pilot/B/e2/synthetic-proxy-windows/notes.md) · [E4 최초 실행](../../results/week14/pilot/B/e4/synthetic-proxy-windows/notes.md)
- E2 통합 정정본에서 9회 모두 사전 기대와 일치했다. 요청 27건 중 미끼에 배정된 9건에서 HTTP 200과 `fork_result=ok`, 배정되지 않은 18건에서 HTTP 400과 `fork_result=pool_exhausted`를 관측했다. 연결 종료 뒤 테스트 백엔드에 남은 세션은 매회 0개였다. [요약](../../results/week14/pilot/B/e2/synthetic-proxy-windows-v2/summary.csv) · [프록시 이벤트 원자료](../../results/week14/pilot/B/e2/synthetic-proxy-windows-v2/raw.json)
- E4 통합 정정본에서 예열 3회와 집계 30회가 모두 성공했다. 클라이언트 종료부터 `/pool`에서 슬롯 복귀를 관측하기까지 중앙값은 1183.95ms, 범위는 1167.59~1224.14ms, IQR은 14.71ms였다. [요약](../../results/week14/pilot/B/e4/synthetic-proxy-windows-v2/summary.csv) · [표본 원자료](../../results/week14/pilot/B/e4/synthetic-proxy-windows-v2/raw.json)

## 결과 해석과 대안 설명

- 풀 API를 직접 호출한 첫 E2에서 배정 불가는 `Pool.acquire()`가 슬롯을 돌려주지 않은 경우다. 후속 시험은 클라이언트 HTTP 상태와 프록시 이벤트도 관측한다.
- 후속 E4 측정값에는 소켓 종료 전달, 반납, 기존 자식의 종료, 새 자식의 기동과 READY, 스레드 스케줄링 및 HTTP 폴링 지연이 포함된다. 앞서 완료한 상태 복원은 측정 구간 밖이다. 첫 pilot의 시작점은 `Pool.release()` 호출 직전, 종료점은 `Pool.status()`의 첫 `available` 관측이었다. 두 수치의 차이만으로 소켓 종료 전달 시간을 추정할 수 없다.

## 반례 분류와 남은 한계

- C11에서 사용 가능한 슬롯이 없어 배정하지 못하는 경우는 작은 풀을 선택한 데서 오는 용량 한계(SCOPE)다.
- C11·C12에서 기존 `/pool` 조회와 슬롯 재생성이 구현되지 않아 관측 절차가 실패한 것은 구현 오류(BUG)였다. 해당 수정 근거는 13주차 [반례 기록](../../results/counterexamples.md)과 [수정 후 로그 안내](../../results/after/NOTES.md)에 있다.

## AI 활용과 확인 범위

- AI 작성 및 실행은 Codex가 맡았다. 위 명령에 해당하는 시험 실행 결과는 각 pilot 폴더에 보관했다.
- 사람 직접 확인은 미기록이다.

## 작성자가 보고서에 쓸 수 있는 문장

- 14주차 Windows 직접 풀 시험에서 풀 크기 0, 1, 2는 기존 배정을 유지한 세 번의 순차 요청 중 각각 0, 1, 2건을 배정했다. 조건별 세 번의 반복에서 같은 결과가 나왔다. [E2 원자료](../../results/week14/pilot/B/e2/direct-pool-windows/raw.json)
- 테스트 백엔드를 연결한 Windows 통합 예비 시험에서 풀 고갈 18건 모두 클라이언트의 HTTP 400 응답과 프록시의 `pool_exhausted` 기록을 확인했다. [E2 통합 원자료](../../results/week14/pilot/B/e2/synthetic-proxy-windows-v2/raw.json)
- Windows에서 단일 슬롯의 직접 반납부터 배정 가능 상태를 관측하기까지 30개 표본의 중앙값은 1178.28ms였다. [E4 요약](../../results/week14/pilot/B/e4/direct-pool-windows/summary.csv)
- 직접 반납 시험의 집계 대상 30회 모두 기존 프로세스의 종료와 같은 슬롯을 맡은 새 프로세스의 동작을 확인했다. [E4 원자료](../../results/week14/pilot/B/e4/direct-pool-windows/raw.json)
- Windows 통합 예비 시험에서 클라이언트 연결 종료 직전부터 같은 슬롯의 `available` 응답까지 중앙값이 1183.95ms였고, 집계 30회에서 시간 초과는 없었다. [E4 통합 요약](../../results/week14/pilot/B/e4/synthetic-proxy-windows-v2/summary.csv)

## 누락과 다음 확인

- 후속 pilot은 테스트 백엔드의 정상 GET으로 세션을 넘겼다. 명세 12절의 하트비트 과다 읽기 입력과 운영 백엔드의 거부 판단은 확인 범위 밖이다.
- Windows·macOS 공식 본측정은 D/C가 같은 동결 커밋으로 완료했다. 원논문 수치의 재현 실험은 수행하지 않았으며 로컬 구현 수치와 직접 비교하지 않는다.
- 기존 `tests/test_pool.py`의 pytest 실행은 시험에 사용한 Python 환경에 pytest가 없어 미실행이다.

## C의 도구 수정 (B 동의 후, 2026-12-03)

- B의 동의를 받아 C가 [E2](../../experiments/e2_pool.py), [E4](../../experiments/e4_recycle.py), [공용 드라이버](../../experiments/_pool_fixture.py), [E2 기대값](../../experiments/expected/e2.json)을 본측정용으로 고쳤다. 브랜치 `week14-c-b-tools-main`.
- 변경 1: `--phase`가 `pilot`만 받던 것을 `pilot`/`main`으로 바꿨다. 생략하면 E1·E3와 같이 출력 경로로 판단한다. `main`은 `_common.prepare`의 FREEZE 검사를 그대로 받는다.
- 변경 2: 테스트 백엔드의 정상 GET 대신 실제 `hpsim.proxy`를 자식 프로세스로 띄우고 `cases/fixed/attack.json`의 ② 공격(`hi`, len=64)을 보낸다. PROTOCOL.md의 E2 조건 "honeypatched, redact=on, 공격 연결 3개 유지"와 E4의 "점유 후 연결 종료부터"에 맞추기 위함이다.
- 변경 3: E2 기대값에 입력(`input`)과 요청별 실제 비밀 노출 0(`leaked_per_request`)을 추가했다. 배정·400 건수와 프록시 관측 기대값은 B의 사전 기대값 그대로다.
- 변경 4: E4는 프록시가 별도 프로세스라 기존 미끼 프로세스의 종료를 직접 볼 수 없다. 대신 시간 측정 뒤 새 연결의 공격이 같은 슬롯으로 포크되는지(`replacement_serves`)를 검증한다.
- 위 「실제 결과」의 pilot 수치는 수정 전 테스트 백엔드 방식이다. 수정 후 실제 프록시 기반 본측정은 PR #16·#17로 저장소에 반영됐으며 마지막 취합 절에 연결했다.

## 2026-12-05 본측정 근거 취합

동결 커밋 `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`의 E2·E4를 D Windows·C Mac에서 순차 실행했다. E2는 양쪽 모두 9/9, E4는 각각 예열 3회와 본측정 30회 전부 성공했다. E2의 미끼 배정/400은 pool=0/1/2에서 0/3, 1/2, 2/1이며 모든 연결의 leaked는 0이다. 양 OS E2 CSV는 같다.

E4 본측정 중앙값은 Windows 375.837ms, Mac 51.329ms다. 같은 슬롯의 연결 종료 직전부터 available 첫 관측까지이며 폴링과 종료·기동·READY 지연을 포함한다. 환경이 달라 OS 간 속도 우열을 결론내리지 않는다. 과거 pilot 수치는 최종 E4 대표값으로 쓰지 않는다.

[양 OS 취합](../../results/week14/cross_os/README.md), [Windows E2](../../results/week14/windows/e2/summary.csv), [Mac E2](../../results/week14/macos/e2/summary.csv), [Windows E4](../../results/week14/windows/e4/summary.csv), [Mac E4](../../results/week14/macos/e4/summary.csv)에 근거가 있다. 이번 취합은 Codex의 원자료 대조이며 B의 새 사람 검토를 주장하지 않는다. 사람 확인은 기록된 범위만 사용한다.

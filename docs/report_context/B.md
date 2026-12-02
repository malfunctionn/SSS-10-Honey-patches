# 14주차 B 파트 보고서 근거

## 맡은 범위와 실제 기여

- E2 미끼 풀 용량 시험과 E4 슬롯 복귀 시간 시험을 작성했다. 두 도구는 `Pool` 공개 API를 사용하는 pilot 전용이다.
- 시험 도구는 [E2](../../experiments/e2_pool.py)와 [E4](../../experiments/e4_recycle.py)에 있다. [E2 사전 기대값](../../experiments/expected/e2.json)은 실행 전에 `310a2ac12ac7f65bc383fe3ae3f3b7f15f23cdb2`로 커밋했다.

## 실행 기준과 환경

- 코드 커밋은 `5f031a227aaf135b41e5337d593a3f98e29b7b5d`다. [팀 프로토콜](../week14/PROTOCOL.md)의 기록 기준은 `ffa60055a1a3fa877811a2d3c97ee97d772596f9`다.
- Windows 10.0.26300 AMD64, Python 3.12.14에서 두 pilot을 순차 실행했다. 아래 명령은 재현용 표기다. 실제 실행은 같은 Python 버전의 실행 파일을 직접 호출했다.

```text
python experiments/e2_pool.py --repeat 3 --out results/week14/pilot/B/e2/direct-pool-windows
python experiments/e4_recycle.py --warmup 3 --n 30 --out results/week14/pilot/B/e4/direct-pool-windows
```

## 사전 기대와 근거

- E2는 매회 새 풀에서 모의 클라이언트 세 개가 차례로 슬롯 배정을 요청하고, 세 번째 시도까지 먼저 배정받은 슬롯을 점유한다. 풀 크기 0, 1, 2에서 배정과 배정 불가 건수는 각각 0/3, 1/2, 2/1로 예상했다. 근거는 [명세 8절과 12절](../SPEC.md)이다.
- E4는 슬롯 하나가 `running`임을 먼저 확인한다. `Pool.release()` 직전부터 같은 이름의 슬롯이 `Pool.status()`에서 `available`로 관측될 때까지 `perf_counter()`로 잰다. 폴링 간격은 0.01초, 제한 시간은 `config.READY_TIMEOUT` 20초다. 관측 직후 기존 프로세스의 종료 및 같은 슬롯에 새 프로세스가 배정되는지 확인한다.

## 실제 결과

- E2는 조건별 3회씩 총 9회가 사전 기대와 일치했다. 풀 크기 0, 1, 2의 배정/배정 불가 건수는 모든 반복에서 각각 0/3, 1/2, 2/1이었다. [요약](../../results/week14/pilot/B/e2/direct-pool-windows/summary.csv) · [배정 원자료](../../results/week14/pilot/B/e2/direct-pool-windows/raw.json) · [콘솔](../../results/week14/pilot/B/e2/direct-pool-windows/console.txt)
- E4는 예열 3회와 집계 대상 30회가 모두 성공했다. 집계 대상의 중앙값은 1178.28ms, 범위는 1144.37~1288.78ms, IQR은 19.88ms였다. [요약](../../results/week14/pilot/B/e4/direct-pool-windows/summary.csv) · [표본 원자료](../../results/week14/pilot/B/e4/direct-pool-windows/raw.json) · [콘솔](../../results/week14/pilot/B/e4/direct-pool-windows/console.txt)

## 결과 해석과 대안 설명

- E2에서 배정 불가는 `Pool.acquire()`가 슬롯을 돌려주지 않은 경우다. 이 시험에서 확인한 값은 풀 용량과 배정 상태에 한정된다.
- E4 측정값에는 반납 호출, 기존 자식의 종료, 새 자식의 기동과 READY, 재생성 스레드 스케줄링, 폴링 관측 지연이 포함된다. 클라이언트 연결 종료 전달과 HTTP 조회 시간은 미측정이다. 각 단계의 시간과 원논문 기법의 복원 시간은 별도로 검증하지 않았다.

## 반례 분류와 남은 한계

- C11에서 사용 가능한 슬롯이 없어 배정하지 못하는 경우는 작은 풀을 선택한 데서 오는 용량 한계(SCOPE)다.
- C11·C12에서 기존 `/pool` 조회와 슬롯 재생성이 구현되지 않아 관측 절차가 실패한 것은 구현 오류(BUG)였다. 이번 E4 pilot이 확인한 범위는 슬롯의 재생성이다. `/pool` 통합 경로의 수정 근거는 13주차 [반례 기록](../../results/counterexamples.md)과 [수정 후 로그 안내](../../results/after/NOTES.md)에 있다.

## AI 활용과 확인 범위

- AI 작성 및 실행은 Codex가 맡았다. 위 명령에 해당하는 시험 실행 결과는 각 pilot 폴더에 보관했다.
- 사람 직접 확인은 미기록이다.

## 작성자가 보고서에 쓸 수 있는 문장

- 14주차 Windows 직접 풀 시험에서 풀 크기 0, 1, 2는 기존 배정을 유지한 세 번의 순차 요청 중 각각 0, 1, 2건을 배정했다. 조건별 세 번의 반복에서 같은 결과가 나왔다. [E2 원자료](../../results/week14/pilot/B/e2/direct-pool-windows/raw.json)
- Windows에서 단일 슬롯의 직접 반납부터 배정 가능 상태를 관측하기까지 30개 표본의 중앙값은 1178.28ms였다. [E4 요약](../../results/week14/pilot/B/e4/direct-pool-windows/summary.csv)
- 직접 반납 시험의 집계 대상 30회 모두 기존 프로세스의 종료와 같은 슬롯을 맡은 새 프로세스의 동작을 확인했다. [E4 원자료](../../results/week14/pilot/B/e4/direct-pool-windows/raw.json)

## 누락과 다음 확인

- 명세 12절의 프록시 기반 E2에서 요구하는 HTTP 400과 실제 `fork_result`, E4에서 요구하는 클라이언트 종료 시점부터 `/pool` 조회까지의 시간은 미실행이다. 이 pilot으로 공식 E2·E4의 결과를 채울 수 없다.
- Windows·macOS 공식 본측정과 원논문 수치 검증은 이 작업에서 수행하지 않았다.
- 기존 `tests/test_pool.py`의 pytest 실행은 시험에 사용한 Python 환경에 pytest가 없어 미실행이다.

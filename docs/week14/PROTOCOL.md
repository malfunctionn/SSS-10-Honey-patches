# 14주차 측정 프로토콜

이 문서는 본측정 전 합의할 실행 규칙이다. 명세 12절의 실험 조건을 구체화한다. 결과를 보고 규칙을 바꾸지 않는다. 변경이 필요하면 사유와 새 프로토콜 커밋을 남기고 새 측정 묶음으로 처음부터 수행한다.

## 실험 조건

| 실험 | 변수와 고정 조건 | 횟수 | 지표 |
|---|---|---|---|
| E1 | honeypatched, pool=2, attack·freed_session·leak_freed, redact on/off/nofreed | 9개 조건 각 3회 | leaked, redacted, status, handled_by |
| E2 | honeypatched, redact=on, 공격 연결 3개 유지, pool=0/1/2 | 각 조건 3회 | decoy 수, 400 수, fork_result |
| E3 | attack 두 번째 요청, mode 3개, 새 프록시 | mode별 예열 3회와 본측정 30회 | 중앙값, 표본 표준편차, 최소·최대, IQR |
| E4 | pool=1, 점유 후 연결 종료부터 같은 미끼 슬롯 available 관측까지 | 예열 3회와 본측정 30회 | 경과 시간 중앙값, 최소·최대, IQR |

E1·E2에는 시간 예열을 두지 않는다. 조건마다 새 프록시로 시작한다. E3의 mode 순서는 unpatched, patched, honeypatched로 고정한다. E3·E4 예열은 전체 작업을 동일하게 3회 수행한 뒤 요약에서만 제외하고 원자료에는 남긴다.

E4의 시작은 running 슬롯을 확인한 후 클라이언트 close 직전 perf_counter다. 종료는 같은 슬롯이 /pool에서 available로 관측된 시점이다. 0.01초 간격 폴링, config.READY_TIMEOUT 제한 시간을 사용한다. 연결 종료 전달·반납·종료·기동·READY·폴링 지연이 포함되므로 순수 Popen 시간이나 논문 복원 시간으로 해석하지 않는다.

E3·E4는 실패와 시간 초과를 포함해 30회 시도한다. 실패를 지우거나 성공 표본을 보충해 30개로 맞추지 않는다. 성공 표본 수와 실패 수를 따로 쓰고, 실패가 있으면 불완전 측정으로 표시한다. 로그 저장 실패도 기록한다. 실행 자체가 불가능하면 측정 불가로 남긴다. 임의 0ms를 채우지 않는다.

느린 값의 사후 제외는 하지 않는다. 긴 측정 중 재부팅·환경 변경·프로세스 잔류 등 조건이 바뀌면 해당 묶음을 보존하고 중단 사유를 적는다. 재측정은 새로운 이름의 묶음으로 저장한다. 대표값을 고르기 위해 더 좋은 묶음만 선택하지 않는다.

표본 표준편차의 분모는 n-1이다. IQR은 정렬 후 전체 표본의 중앙값을 제외한 하위·상위 절반 각각의 중앙값으로 Q1·Q3를 계산하고 Q3-Q1을 쓴다. 성공 표본 1개 이하이면 표준편차는 null, 0개면 요약값 모두 null로 둔다. n=1의 Q1·Q3는 그 값이다.

## 공통 CLI

```text
python experiments/e1_redaction.py --repeat 3 --out results/week14/<os>/e1
python experiments/e2_pool.py --repeat 3 --out results/week14/<os>/e2
python experiments/e3_latency.py --warmup 3 --n 30 --out results/week14/<os>/e3
python experiments/e4_recycle.py --warmup 3 --n 30 --out results/week14/<os>/e4
```

Windows는 py, Mac은 python3를 사용한다. <os>는 windows 또는 macos다. 예비 실행은 results/week14/pilot/<역할>/<실험>/<묶음>/로 분리한다. 기존 결과를 덮어쓰려면 새 묶음 경로를 쓴다.
E1~E4 도구는 main에 반영됐다. 실제 본측정은 동결 선언 후 같은 COMMIT으로 수행한다.

## 출력 파일 계약

각 --out 폴더에 metadata.json, raw.json, summary.csv, notes.md를 둔다. raw.json은 표본 배열, metadata.json은 단일 객체다. console.txt에는 실제 실행 출력을 보존한다. 실패 시에도 가능한 범위의 파일을 먼저 저장한다.

metadata.json 필수 필드:
experiment, phase(pilot/main), run_id, os, os_version, architecture, python_version, commit, dirty, command, protocol_commit, warmup, planned_runs, started_at, poll_interval_seconds(E4), errors.
commit은 실제 측정 코드의 전체 해시다. protocol_commit은 사전 확정 프로토콜이 들어간 실제 커밋이며 임의 값을 쓰지 않는다. 개인 PC 절대경로 대신 저장소 상대 명령을 기록한다. 날짜는 측정 조건의 기록용이며 결정적 본문 생성에 쓰지 않는다.

raw.json의 각 표본에는 condition, attempt, is_warmup, ok, observations, elapsed_ms(해당 시), error를 둔다. E1의 observations는 요청별 leaked/redacted/status/handled_by, E2는 연결별 판정과 총계다. 기대값과 대조한 결과도 기록한다. elapsed_ms는 실패 시 null이다.

summary.csv는 experiment, condition, attempted, succeeded, failed, median_ms, stdev_ms, min_ms, max_ms, q1_ms, q3_ms, iqr_ms, leaked, redacted, decoy_count, reject_count 열을 가진다. 해당 없는 칸은 비운다. E1에서 요청이 여러 개면 condition에 시나리오·policy·요청 번호를 포함해 행을 나눈다. E2의 fork_result 상세 분포는 notes.md 또는 raw.json에 둔다.

notes.md에 입력·사전 기대·관찰·해석·오차·미실행을 구분한다. 표 요약과 정확한 증거 경로를 넣는다. JSON/CSV는 UTF-8·LF로 저장한다. 표준 라이브러리로 구현하고 새 공통 모듈이 꼭 필요하면 소유권부터 협의한다.

## 기준 코드 동결

13주차 확인 코드 d7b9052는 시작점이다. 실험 도구가 없는 상태이므로 본측정 커밋으로 미리 고정하지 않는다.
A·B·D 도구가 모두 main에 들어가고 회귀검증이 통과한 뒤 D가 실제 커밋을 FREEZE.md에 적고 READY로 바꾼다. FREEZE 문서 커밋은 실행 커밋보다 나중이어도 되며 측정 파일은 실행 커밋을 기록한다.
C·D는 같은 실행 커밋을 새 clone/worktree로 사용한다. 실행 직전 핵심코드·시나리오·실험 도구가 깨끗한 상태인지 확인한다. 결과 파일만 새로 생긴 것은 동작 코드 변경과 구분한다.
본측정 중 핵심코드·실험기·기대값이 바뀌면 새 기준을 지정하고 양 OS 모두 새 묶음으로 재실행한다. 결과나 문서만 추가된 경우 코드 동일성을 기록한다.

## 실행과 해석

한 PC에서 측정 작업을 병렬 실행하지 않는다. 기존 프로세스가 없음을 확인하고 Python 버전 하나를 고정한다. Mac과 Windows에서 각각 실행하되 OS 간 응답 시간 우열을 결론내리지 않는다. 결정적 수치·본문만 OS 간 비교한다.
기본 demo와 extra suite의 합격 판정과 시간 실험을 구분한다. 실제 비밀 노출은 보호 off/nofreed 설정에서 의도된 결과일 수 있다. 모든 입력에서 비밀 0이라는 주장으로 확대하지 않는다.
E1·E2 기대값은 실행 전에 커밋하며 실행 실패에 맞춰 바꾸지 않는다. E3의 속도 차는 합격/실패의 기준이 아니다. E4와 E3의 측정 구간이 다르므로 같은 지표처럼 비교하지 않는다.

## 동결 선언과 실행 체크아웃의 구분

READY 선언은 측정 코드 이후의 문서 커밋에 저장되므로 코드 COMMIT 자체의 FREEZE.md에는 WAITING이 남아 있을 수 있다.
공통 헬퍼는 작업 파일을 덮어쓰지 않고, clone에서 받은 origin/main의 커밋된 FREEZE.md를 읽는다. origin/main이 없는 독립 저장소에서는 HEAD의 커밋된 선언을 사용한다.
선언의 COMMIT과 실행 HEAD가 정확히 같아야 하며 코드·실험기·입력·테스트·프로토콜에 미커밋 변경이 없어야 한다. 선언의 PROTOCOL_COMMIT은 실행 체크아웃에서 프로토콜이 마지막으로 바뀐 커밋과 같아야 한다. 선언 커밋은 실행 커밋의 후손이어야 한다.
측정 전에 전체 clone을 받고 git fetch origin main으로 선언을 최신화한 뒤 지정 COMMIT으로 detached checkout한다. 얕은 clone은 사용하지 않는다. metadata에 freeze_manifest_ref와 freeze_manifest_commit도 기록한다.
이 변경은 동결 선언을 읽는 절차만 고친 것으로, 변수·표본 수·예열·제외 기준은 바꾸지 않는다. E1·E2 main의 repeat는 3, E3·E4 main의 warmup은 3, n은 30으로 검사한다.

# 14주차 macOS 본측정

2026-12-03 C의 Mac에서 회귀검증 후 E1 → E2 → E3 → E4를 순차 실행했다. 재실행 없이 첫 본측정 묶음을 모두 보존했다. 각 실험 폴더의 notes.md는 실험기가 쓴 원본이며 수정하지 않았다. 이 문서가 macOS 묶음의 설명이다.

## 환경과 실행 기준

- OS: macOS 26.6.2 (빌드 25G83), arm64
- CPU·메모리: Apple M4 Pro, 논리 CPU 12개, 25,769,803,776바이트(`sysctl` 조회값)
- Python: 3.13.13 (PATH의 기본 `python3`)
- 실행 코드 COMMIT: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`
- PROTOCOL_COMMIT: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`
- 실험기가 읽은 READY 선언: `origin/main` `b4a3223c6db469cc3e20a828883e2fd8ce0f1263` (READY 커밋 `717e61f` 이후 Windows 결과 머지까지 포함한 main. FREEZE.md 내용은 같다)
- GitHub에서 받은 전체 새 clone을 COMMIT에 detached checkout해 실행했다. 실행 전 `git status --short`는 비어 있었고, 각 metadata의 `dirty`는 false다.
- 실행 구간: 2026-12-03 17:59:42~18:03:25 KST. 명령별 시각·종료 코드는 [execution/execution.json](execution/execution.json)에 있다.

명령은 병렬로 실행하지 않았다. 측정 전과 각 명령 후 `pgrep -f hpsim`으로 센 hpsim 프로세스는 모두 0개였다. 다른 앱의 부하 격리는 하지 않았으므로 잡음 없는 환경이라고 주장하지 않는다.

실행 중 한 번 셸 인용 오류가 있었다(18:01:22). E1·E2 명령 전체가 파일 이름 하나로 python3에 넘어가 "can't open file"로 종료 코드 2가 났다. 실험 코드는 실행되지 않았고 출력 폴더도 생기지 않았다. 측정 시도가 아니므로 재실행으로 보지 않는다. 바로 다음 명령(18:01:26)부터가 본측정이다.

## 회귀검증

| 검증 | 결과 | 원자료 |
|---|---|---|
| python3 demo.py | 5종 27/27, ALL PASS | [demo-console.txt](regression/demo-console.txt), [demo.json](regression/demo.json) |
| python3 -m pytest -q -p no:cacheprovider | 114 passed in 28.19s | [pytest.txt](regression/pytest.txt) |
| python3 -m hpsim.cli suite cases/extra --out results/week14/macos/regression | 22종 156/156, ALL PASS | [suite.json](regression/suite.json), [suite.txt](regression/suite.txt), [extra-console.txt](regression/extra-console.txt) |

suite 출력 경로는 FREEZE.md 명령 그대로 `regression/`이다(Windows는 `regression/extra/`). demo.py는 측정 clone의 추적 파일 `results/demo.json`, `results/demo.txt`를 덮어쓴다. 이 두 경로는 실험기의 dirty 검사 대상(`src`, `hpsim`, `cases`, `experiments`, `tests`, `PROTOCOL.md`)이 아니다. 사본을 `regression/`에 두었고 clone의 변경은 커밋하지 않았다.

## E1: redaction 정책

사전 기대값은 동결 코드의 `experiments/expected/e1.json`이다. honeypatched, pool=2에서 입력 3종 × 정책 3종을 각 3회, 27/27 성공했다. 요청 54건의 status·handled_by·forked·leaked·redacted를 raw.json의 actual과 expected/e1.json을 직접 대조해 다시 확인했고 불일치는 0건이다.

| 입력 | on leaked/redacted | off leaked/redacted | nofreed leaked/redacted |
|---|---:|---:|---:|
| attack 요청 2 | 0/4 | 2/0 | 0/3 |
| freed_session 요청 2 | 0/5 | 5/0 | 2/3 |
| leak_freed 요청 1 | 0/4 | 3/0 | 1/3 |

수치는 공격 요청 1회의 관측값이며 세 반복에서 같다. 반복 합계가 아니다.

근거: [raw.json](e1/raw.json), [summary.csv](e1/summary.csv), [metadata.json](e1/metadata.json), [console.txt](e1/console.txt).

## E2: pool 점유

실제 hpsim 프록시에서 attack.json 요청 2로 연결 3개를 열어 둔 채 pool=0/1/2를 각 3회, 9/9 성공했다. 시도마다 미끼 배정/400 응답은 0/3, 1/2, 2/1이다. 미끼 배정은 모두 `fork_result=ok`·status 200, 400은 모두 `pool_exhausted`였고, 모든 연결의 leaked는 0이다.

근거: [raw.json](e2/raw.json), [summary.csv](e2/summary.csv), [metadata.json](e2/metadata.json), [console.txt](e2/console.txt).

## Windows와 결정적 출력 비교

E1·E2 `summary.csv`를 main의 `results/week14/windows/`(D, 같은 COMMIT)와 줄바꿈(CRLF)만 맞춰 비교했다. 두 파일 모두 완전히 같다. 회귀검증 건수(demo 27/27, suite 156/156, pytest 114 passed)도 같다. E3·E4 시간은 OS 간 비교하지 않는다.

## E3·E4: 시간 측정

| 실험·조건 | 성공/시도 | 중앙값(ms) | 표본 표준편차(ms) | 최소~최대(ms) | IQR(ms) |
|---|---:|---:|---:|---:|---:|
| E3 unpatched | 30/30 | 0.496 | 0.051 | 0.417~0.648 | 0.067 |
| E3 patched | 30/30 | 0.504 | 0.068 | 0.441~0.835 | 0.044 |
| E3 honeypatched | 30/30 | 2.057 | 0.073 | 1.870~2.168 | 0.106 |
| E4 pool=1 | 30/30 | 51.329 | 1.147 | 47.661~52.509 | 1.442 |

E3는 mode별 예열 3회 + 본측정 30회로 원자료 99개, E4는 예열 3회 + 30회로 33개다. 예열은 raw.json에 남기고 집계에서만 뺐다. 예열·본측정 실패는 0회이며 제외하거나 대체한 표본은 없다. raw.json에서 중앙값·표준편차·최소·최대·사분위를 따로 계산해 summary.csv와 같음을 확인했다.

E3 구간은 새 프록시에서 attack 요청 2 시작부터 응답 본문 수신까지다. 이 Mac에서 honeypatched 중앙값은 unpatched보다 약 1.56ms 컸고, honeypatched의 최솟값(1.870ms)이 다른 두 모드의 최댓값(0.648, 0.835ms)보다 크다. 이 차이는 이 구현의 포크 경로(제어 호출, 스냅샷, 204 표식 뒤 미끼 재전송) 전체의 비용이며 원인별 기여는 측정하지 않았다. 원논문의 CRIU·memory redaction 지연(6.2절)과 같은 것으로 쓰지 않는다. 공격자의 미끼 판별 성공률도 측정하지 않았다.

E4 구간은 running 슬롯 확인 뒤 클라이언트 close 직전부터 같은 슬롯의 available 첫 관측까지다. 연결 종료 전달·반납·자식 프로세스 종료와 기동·READY·10ms 폴링 지연을 포함한다. 순수 프로세스 기동 시간이나 원논문의 컨테이너 recycle 시간으로 해석하지 않는다. 각 시도에서 타이머 종료 뒤 새 공격이 같은 슬롯에 배정되는지도 확인했다.

근거: [E3 raw](e3/raw.json), [E3 summary](e3/summary.csv), [E3 metadata](e3/metadata.json), [E4 raw](e4/raw.json), [E4 summary](e4/summary.csv), [E4 metadata](e4/metadata.json).

## 출력 검증과 확인 범위

[validation.json](validation.json)에 검증 결과와 이 폴더 파일들의 SHA-256 목록이 있다. 검증 스크립트는 저장소 밖 임시 스크립트이며, 확인 항목은 E1 기대값 직접 대조, E2 fork_result·status 집계, E3·E4 통계 재계산, metadata의 phase·COMMIT·PROTOCOL·dirty·errors·status다. JSON·CSV 관측값은 수정하지 않았다.

Claude Code(Claude Opus 5.5)가 C 담당자의 요청으로 clone, 명령 실행, 출력 검증, 이 문서 작성을 했다. 본측정 명령은 사람이 직접 실행하지 않았다. 2026-12-03 18:10 KST에 C 담당자가 이 문서의 수치를 각 실험의 raw 원자료와 직접 대조했다. 각 metadata.json의 `human_review: not_recorded`는 실행 시점에 실험기가 쓴 값이며 원자료라서 고치지 않았다.

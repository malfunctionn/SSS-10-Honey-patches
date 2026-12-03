# 14주차 Windows 본측정

2026-12-03 D의 Windows 환경에서 회귀검증 후 E1 → E2 → E3 → E4를 순차 실행했다. 재실행 없이 첫 본측정 묶음을 모두 보존했다. 최종보고서는 별도로 작성한다.

## 환경과 실행 기준

- OS: Windows 11, 빌드 26200, AMD64
- Python: 3.14.3
- CPU: AMD Ryzen 7 5800H with Radeon Graphics, 8코어·16논리 프로세서
- 물리 메모리: 16,478,359,552바이트(운영체제 조회값)
- 실행 코드 COMMIT: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`
- PROTOCOL_COMMIT: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`
- READY 선언 커밋: `717e61f30767e9cb86a9a4413040d6f6477689ac` (`origin/main`)
- 전체 새 clone의 detached checkout에서 실행했으며 각 metadata의 dirty는 false다.
- 실행 구간: 2026-12-03 17:20:06~17:24:42 KST. 원래 UTC 시각과 종료 코드는 [execution/execution.json](execution/execution.json)에 있다.

동일 PC의 실험 명령을 병렬로 실행하지 않았다. 별도의 부하 격리나 백그라운드 앱 전체 중단은 확인하지 않았으므로 잡음이 없는 환경이라고 주장하지 않는다. 측정 전후 hpsim 프로세스는 0개였으며 종료 후 조회 결과는 [validation.json](validation.json)에 기록했다.

## 회귀검증

| 검증 | 결과 | 원자료 |
|---|---|---|
| py demo.py | 5종 27/27, ALL PASS | [demo-console.txt](regression/demo-console.txt), [demo.json](regression/demo.json) |
| py -m pytest -q -p no:cacheprovider | 114 passed in 71.83s | [pytest.txt](regression/pytest.txt) |
| py -m hpsim.cli suite cases/extra --out results/week14/windows/regression/extra | 22종 156/156, ALL PASS | [suite.json](regression/extra/suite.json), [extra-console.txt](regression/extra-console.txt) |

pytest만 임시 설치 위치의 테스트 패키지를 PYTHONPATH로 지정했다. E1~E4는 별도 PYTHONPATH 추가 없이 표준 라이브러리로 실행했다. demo 실행이 쓴 기존 results/demo 파일은 이 폴더에 복사한 뒤 원래 이력으로 복원했다.

## E1: redaction 정책

사전 기대값은 동결 코드의 experiments/expected/e1.json이며 실행 후 바꾸지 않았다. honeypatched, pool=2에서 입력 3종과 정책 3종을 각각 3회 실행해 27/27 성공했다. 모든 요청의 status·handled_by·forked·leaked·redacted가 기대값과 같았다.

| 입력 | on leaked/redacted | off leaked/redacted | nofreed leaked/redacted |
|---|---:|---:|---:|
| attack 요청 2 | 0/4 | 2/0 | 0/3 |
| freed_session 요청 2 | 0/5 | 5/0 | 2/3 |
| leak_freed 요청 1 | 0/4 | 3/0 | 1/3 |

수치는 해당 공격 요청 1회의 leaked/redacted 관측값이며 세 반복에서 동일하다. 반복 합계가 아니다. on에서 세 입력의 공격 요청 leaked는 0이며, off와 nofreed의 노출은 해당 정책의 사전 기대값이다. 보호 off/nofreed에서도 무조건 비밀 노출이 0이라는 뜻으로 확대하지 않는다.

근거: [raw.json](e1/raw.json), [summary.csv](e1/summary.csv), [metadata.json](e1/metadata.json), [console.txt](e1/console.txt).

## E2: pool 점유

실제 hpsim 프록시에서 attack.json의 두 번째 공격 요청으로 연결 3개를 유지했다. pool=0/1/2를 각 3회 실행해 9/9 성공했다. 각 시도의 미끼 배정/400 응답은 각각 0/3, 1/2, 2/1이며 모든 연결의 leaked는 0이다. 미끼 배정은 fork_result=ok, 풀 부족 응답은 pool_exhausted와 일치했다. 수치는 연결 3개를 유지하는 한 시도의 건수다.

근거: [raw.json](e2/raw.json), [summary.csv](e2/summary.csv), [metadata.json](e2/metadata.json), [console.txt](e2/console.txt).

## E3·E4: 시간 측정

| 실험·조건 | 본측정 성공/시도 | 중앙값(ms) | 표본 표준편차(ms) | 최소~최대(ms) | IQR(ms) |
|---|---:|---:|---:|---:|---:|
| E3 unpatched | 30/30 | 13.307 | 8.562 | 2.171~26.953 | 14.301 |
| E3 patched | 30/30 | 13.190 | 7.887 | 1.998~26.910 | 13.469 |
| E3 honeypatched | 30/30 | 34.290 | 17.648 | 9.600~74.383 | 23.376 |
| E4 pool=1 | 30/30 | 375.837 | 20.217 | 333.094~446.262 | 20.598 |

E3는 mode별 예열 3회와 본측정 30회로 원자료 99개를 보존했다. E4는 예열 3회와 본측정 30회로 원자료 33개를 보존했다. 예열은 원자료에 남기고 위 집계에서만 제외했다. 본측정 실패·예열 실패는 모두 0회이며 느린 값의 제외나 대체 표본은 없다.

E3의 구간은 새 프록시에서 attack 두 번째 요청 시작부터 응답 본문 수신까지다. 이 Windows 실행에서 honeypatched 중앙값이 더 컸지만, 각 모드의 분포에 변동이 있고 공격자의 미끼 판별 성공률이나 지연 원인별 기여는 측정하지 않았다.

E4의 구간은 running 슬롯 확인 후 클라이언트 close 직전부터 같은 슬롯의 available 첫 관측까지다. 연결 종료 전달·반납·자식 프로세스 종료와 기동·READY·10ms 폴링 지연을 포함한다. 순수 프로세스 기동 시간 또는 원논문의 컨테이너 복원 시간으로 해석하지 않는다. 타이머 종료 뒤 새 공격이 같은 슬롯에 배정되는지도 각 시도에서 확인했다.

근거: [E3 raw](e3/raw.json), [E3 summary](e3/summary.csv), [E3 metadata](e3/metadata.json), [E4 raw](e4/raw.json), [E4 summary](e4/summary.csv), [E4 metadata](e4/metadata.json).

## 출력 검증과 남은 작업

각 실험의 metadata·raw·CSV·console·notes와 실제 프로세스 출력을 보존했다. 캡처한 텍스트 출력은 줄바꿈만 CRLF에서 LF로 통일했으며 JSON·CSV 관측값은 수정하지 않았다. 실행 코드·프로토콜·READY 선언 해시, 표본 수, 예열 수, 오류 0건과 종료 코드 0을 확인했다. raw에서 시간 통계를 독립 재계산해 CSV와 대조했다. [validation.json](validation.json)의 SHA-256 목록으로 원자료 파일을 확인할 수 있다.

Codex가 실제 명령 실행과 출력 검증, 문서 정리를 수행했다. 사람의 직접 실행·검토는 이 기록에서 주장하지 않는다. stop-slop-ko는 설명 문장 점검에 사용했다. 이 묶음은 Windows 본측정이며 Mac 본측정 완료를 뜻하지 않는다. C의 동일 커밋 Mac 결과가 오면 결정적 관측값을 대조한다. OS 간 시간 우열을 결론내리지 않는다.

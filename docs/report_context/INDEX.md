# 최종보고서 근거 색인

2026-12-05 기준 실험 도구 통합·코드 동결·Windows·Mac E1~E4 본측정과 양 OS 근거 취합을 완료했다. 최종보고서 PDF는 아직 작성하지 않았다.

| 항목 | 근거 |
|---|---|
| 실제 측정 코드·프로토콜 | `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5` |
| 취합 시 원자료 기준 main | `42e916f59fba00c1bfc4759037148abada5a494e` (Mac PR #17 포함) |
| 동결과 재현 절차 | [FREEZE](../week14/FREEZE.md), [PROTOCOL](../week14/PROTOCOL.md) |
| Windows 본측정 | [NOTES](../../results/week14/windows/NOTES.md), [validation](../../results/week14/windows/validation.json), PR #16 |
| Mac 본측정 | [NOTES](../../results/week14/macos/NOTES.md), [validation](../../results/week14/macos/validation.json), PR #17 |
| 양 OS 대조 | [cross_os](../../results/week14/cross_os/README.md), [독립 검증 JSON](../../results/week14/cross_os/verification.json) |
| 보고서 내용과 출처 지도 | [REPORT_BRIEF](REPORT_BRIEF.md) |
| Antigravity neon 인계 | [복사할 전체 지시문](ANTIGRAVITY_PROMPT.md) |
| 강의 최종 요구사항 | [FINAL_REPORT_REQUIREMENTS](../week14/FINAL_REPORT_REQUIREMENTS.md) |

## 역할별 기록

| 역할 | 문서 | 사용할 근거 |
|---|---|---|
| A | [A.md](A.md) | E1 기대값·실험기, WSL pilot 및 양 OS 본측정 취합 |
| B | [B.md](B.md) | E2·E4 도구·pilot 이력, 실제 프록시 본측정과 측정 구간 |
| C | [C.md](C.md) | Mac 전체 본측정, C18·C19 원문 근거, 사람의 원자료 대조 기록 |
| D | [D.md](D.md) | 구조 전환·E3·동결·Windows 본측정, 양 OS 원자료 대조·색인 |

## 핵심 검증

양 OS 모두 pytest 114 passed, demo 27/27, extra 22종 156/156이다. E1 각 27/27, E2 각 9/9, E3 mode별 30/30, E4 각 30/30 성공했다. E3 원자료 99개와 E4 원자료 33개에 예열을 보존했다. 실패 0회다. E1·E2 CSV는 동일하며 demo·suite는 ms를 제외하면 SAME이다.

| OS | 실험·조건 | 성공/시도 | 중앙값(ms) | 표본 표준편차(ms) | 최소~최대(ms) | IQR(ms) |
|---|---|---:|---:|---:|---:|---:|
| Windows | E3 unpatched | 30/30 | 13.307 | 8.562 | 2.171~26.953 | 14.301 |
| Windows | E3 patched | 30/30 | 13.190 | 7.887 | 1.998~26.910 | 13.469 |
| Windows | E3 honeypatched | 30/30 | 34.290 | 17.648 | 9.600~74.383 | 23.376 |
| Windows | E4 pool=1 | 30/30 | 375.837 | 20.217 | 333.094~446.262 | 20.598 |
| macOS | E3 unpatched | 30/30 | 0.496 | 0.051 | 0.417~0.648 | 0.067 |
| macOS | E3 patched | 30/30 | 0.504 | 0.068 | 0.441~0.835 | 0.044 |
| macOS | E3 honeypatched | 30/30 | 2.057 | 0.073 | 1.870~2.168 | 0.106 |
| macOS | E4 pool=1 | 30/30 | 51.329 | 1.147 | 47.661~52.509 | 1.442 |

시간 표는 OS별 관찰이며 OS 성능 우열을 뜻하지 않는다. E3는 공격 요청 시작부터 본문 수신까지, E4는 연결 종료 직전부터 같은 슬롯 available 관측까지다. E4를 순수 기동 시간으로 쓰지 않는다.

## 반례·원논문 근거·확인 범위

C18은 원논문 3절·4.2절의 연결 단위 설계에서 도출한 PAPER 판단이다. 원논문이 새 연결 이탈을 한계로 명시했다고 쓰지 않는다. C19의 타이밍 탐지 채널 범주는 원논문 2.2절 요구사항 2·7절 Deception에 근거가 있으며, 로컬 지연의 크기와 원인은 별도 구현상 관찰이다. 기여 분해·공격자 판별 성공률은 미측정이다. C의 원문 직접 확인 기록을 출처로 사용하며 이번 취합이 새 원문 검토는 아니다.

13주차 [반례 기록](../../results/counterexamples.md)의 표와 수치는 보존하고 아래 2026-12-03 보완 절을 함께 읽는다. C14는 수정 전 증거가 없어 전후 실측 비교로 쓰지 않는다. 작은 풀의 용량 부족(SCOPE)과 조회·재생성 미구현(BUG)을 구분한다.

13주차 results/bench와 14주차 pilot, readiness는 본측정 대표값에 섞지 않는다. 13주차 extra 20종·144판정과 현재 extra 22종·156판정의 차이는 freed_session 두 파일을 extra로 옮긴 데서 왔다. [MIGRATION](../week14/MIGRATION.json)에 25개 JSON의 바이트 보존 기록이 있다.

AI 작성·에이전트 실행·사람 직접 확인을 구분한다. C의 Mac 원자료 대조는 2026-12-03 18:10 KST 기록이 있고 Windows 사람 직접 확인은 미기록이다. 최종보고서 작성과 GitHub 업로드 뒤 팀장은 저장소 링크와 본인 회고, 팀원은 본인 회고를 사이버캠퍼스에 제출한다. 개인 회고는 저장소에 넣지 않는다.

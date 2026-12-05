# 14주차 실험과 보고서 작성 전 업무

현재 상태(2026-12-05): E1~E4 도구·동결·양 OS 본측정·근거 취합 완료. 최종보고서 작성은 [Antigravity 인계 지시문](../report_context/ANTIGRAVITY_PROMPT.md)으로 이어 간다. 아래 일정·담당 표는 기존 계획 기록이다.

작성일은 2026-12-02이며 제출 마감은 2026-12-07 23:59 KST다. 기존 명세 12절의 실험을 수행하고 보고서용 근거를 모으는 계획이다. 이 문서가 실험 완료를 뜻하지는 않는다.

최종보고서는 사용자가 마지막에 직접 작성한다. 팀원과 각자의 LLM은 실험 도구, 실행 로그, 해석과 출처를 저장소에 올리는 데 집중한다. report/final_report.pdf를 미리 생성하지 않는다.

## 현재 기준

13주차 main 기준은 d7b9052다. Windows와 macOS에서 demo 27/27, 추가 suite 144/144, pytest 105개 통과 기록이 있다. 이번 계획 작성 시 새 본측정은 수행하지 않았다. 기존 bench 두 번은 예비측정이다.

## D 선행 작업 완료와 팀원 시작 방법

구조 변경 d351350이 main에 반영됐다. 실제 모듈은 src/hpsim, 고정 사례는 cases/fixed, 추가 사례는 cases/extra다. A·B는 최신 main을 받은 뒤 지금 시작할 수 있다. C는 원논문 근거 검토를 먼저 진행한다.
E3 도구와 공통 저장 헬퍼는 a910ff7에서 추가됐다. E3 시험 실행은 pilot/D/e3-smoke에 있고, 이후 같은 동결 커밋의 양 OS 공식 본측정을 모두 완료했다.

공통 실험 저장 도구는 experiments/_common.py다. A·B는 experiments/README.md의 API를 그대로 사용하고 수정이 필요하면 D에게 요청한다. 보고서 근거 색인은 ../report_context/INDEX.md에 있다.

## 역할별 소유 파일

| 역할 | 업무 | 소유 파일 |
|---|---|---|
| A | E1 실행기와 사전 기대값을 만든다. on/off/nofreed의 노출·치환 수를 설명하고 C01·C02·C21 분류 근거를 정리한다. | `experiments/e1_redaction.py`, `experiments/expected/e1.json`, `docs/report_context/A.md` |
| B | E2의 pool=0/1/2와 E4 재생성 시간을 측정할 도구를 만든다. 용량 부족과 재생성 버그를 구분하고 측정 구간을 설명한다. | `experiments/e2_pool.py`, `experiments/e4_recycle.py`, `experiments/expected/e2.json`, `docs/report_context/B.md` |
| C | 실험 코드 동결 후 같은 커밋으로 E1~E4를 Mac에서 실행한다. 회귀검증과 종료 프로세스를 확인하고, C18·C19의 원논문 근거를 검토한다. | `results/week14/macos/`, `docs/report_context/C.md` |
| D | E3 측정기를 만들고 도구가 모이면 기준 커밋을 동결한다. Windows E1~E4 본측정, 양 OS 비교, 보고서 근거 색인과 README를 정리한다. | `experiments/e3_latency.py`, `docs/week14/FREEZE.md`, `results/week14/windows/`, `docs/report_context/D.md`, `docs/report_context/INDEX.md`, `README.md` |

A·B는 실험 도구와 해석, C는 Mac 전체 본측정, D는 E3 도구와 Windows 전체 본측정·자료 취합을 맡는다. A·B가 Windows/Mac을 보유하는지와 무관하게 양 OS 공식 실행 담당자를 C·D로 고정한다.

실험 전에 PROTOCOL.md를 읽고 파일 인터페이스를 맞춘다. 각 역할의 전체 LLM 프롬프트는 prompts/A.md~D.md에 있다. 개인별 근거 문서 형식은 ../report_context/TEMPLATE.md를 따른다.

## 권장 일정

| 기한 KST | 업무 | 완료 조건 |
|---|---|---|
| 12/03 23:59 | A E1, B E2·E4, D E3 도구와 사전 기대값 PR | 공통 CLI와 결과 형식, 시험 실행 로그 |
| 12/04 18:00 | 도구 통합과 회귀검증, D가 기준 커밋 동결 | FREEZE.md READY 및 실제 COMMIT |
| 12/05 23:59 | D Windows, C macOS E1~E4 본측정 | 양 OS 원자료·환경·실행 커밋·실패 기록 |
| 12/06 12:00 | A·B 해석 보완, C 분류 근거, D 색인 취합 | A/B/C/D.md와 INDEX.md, 누락 표시 |
| 12/06 이후 | 사용자가 최종보고서 작성 | 근거 자료를 바탕으로 report/final_report.pdf |
| 12/07 제출 전 | 최종 clone 재현과 공개 파일 검토 | README대로 실행, 비밀정보·개인정보 제외 |

위 중간 기한은 팀 운영을 위한 제안이며 수업의 별도 마감이 아니다. 강의 제출 마감은 12/07 23:59다.

## 의존 관계와 완료 순서

A E1, B E2·E4, D E3 도구는 병렬 작성할 수 있다. C는 대기 중 논문 근거를 검토한다.
도구 머지와 회귀검증 후 D가 실제 코드 커밋을 동결한다. 그 뒤 C·D가 같은 코드로 양 OS 본측정을 수행한다.
A·B는 측정 결과의 해석을 보완하고 D는 INDEX.md로 자료를 취합한다. 그 다음 사용자가 보고서를 쓴다.

## 피드백 반영

- 풀 용량 부족은 팀이 정한 범위의 한계(SCOPE)다. 재생성 버그와 구분한다.
- 응답 시간 차는 로컬 구현에서 관찰한 결과다. 재전송·복원·로그 등의 기여를 나눠 측정하지 않았다면 원인을 단정하지 않는다.
- C19를 원논문 한계로 확정하려면 원문 해당 절과 판단 근거가 필요하다. 없으면 잠정 또는 구현상 관찰로 남긴다.
- 예열·반복·제외 규칙은 본측정 전에 확정하고 느린 값도 그대로 보고한다.
- 에이전트가 실행한 로그를 사람이 직접 확인했다고 바꾸지 않는다.
- C02의 H1 위치는 24~43바이트다. 이미 정정된 값을 사용한다.

## 제출 책임

사용자가 최종보고서를 report/final_report.pdf에 올린다. 팀장은 사이버캠퍼스에 공개 저장소 링크와 본인 회고 PDF를, 나머지 팀원은 각자 회고 PDF를 제출한다. 개인 회고는 저장소에 넣지 않는다.

## 2026-12-03 준비 상태 갱신

A E1(PR #12), B E2·E4와 C의 동의받은 보완(PR #14), C의 원논문 검토(PR #13)가 모두 main에 들어왔다. D 회귀검증 뒤 FREEZE.md를 READY로 확정했다. 이 문서 앞의 대기·예정 문구는 계획 당시 기록이며 현재 시작 기준은 FREEZE.md다.
공식 양 OS 본측정과 근거 취합은 완료됐다. 사용자는 취합 자료와 인계 지시문을 사용해 최종보고서를 작성한다.

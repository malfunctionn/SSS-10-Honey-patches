# 최종 반례 목록

2026-12-05 기준으로 13주차 반례와 후속 보완을 취합했다. 수정 전 수치와 당시 입력은 [13주차 원기록](../../results/counterexamples.md)에 보존했다. 아래 입력은 현재 경로로 표시하며 고정 입력·기대값은 바꾸지 않았다. 14주차 최종 시간 수치는 [양 OS 본측정](../../results/week14/cross_os/README.md)을 사용한다.

| 번호 | 현재 입력·검증 | 최종 분류 | 처리와 보고서에 쓸 범위 |
|---|---|---|---|
| C01 | `cases/extra/freed_session_nofreed.json` | 반례 없음 | `nofreed`는 해제 메모리를 보호하지 않는 설정이라 노출이 의도된 결과. 기본값 `on`에서는 노출 0 |
| C02 | `tests/test_cx_memory.py::test_fake_value_predictable` | SCOPE | 공개 고정 시드는 재현성 선택의 한계. 실제 미끼 탐지 성공률 미측정. H1 위치 24~43바이트 |
| C03 | `cases/extra/repeat_attack_two_conns.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C04 | `cases/extra/own_token.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C05 | `cases/extra/unicode_payload.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C06 | `cases/extra/boundary_plus1.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C07 | `cases/extra/len_zero_and_full.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C08 | `cases/extra/bad_input.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C09 | `cases/extra/internal_path.json`, `cases/extra/internal_path_variants.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C10 | `cases/extra/attack_then_normal.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C11 | `cases/extra/pool_exhaust.json` | BUG (미구현) | 수정 후 9/9. C의 `/pool`과 B의 재생성으로 해결. 점유 중 400을 받는 동작은 용량 한계(SCOPE)로 유지 |
| C12 | `cases/extra/pool_regen.json` | BUG (미구현) | 수정 후 6/6. B 재생성과 C `/pool` 반영 |
| C13 | `cases/extra/pool_zero.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C14 | `tests/test_cx_proxy.py::test_c14_decoy_dies_gives_502_and_closes` | 수정 전 미확인, 수정 후 명세 충족 | 수정 후 테스트 통과만 확인. 수정 전 재현 로그가 없어 전후 실측 개선이라고 쓰지 않음 |
| C15 | `cases/extra/idle_timeout.json` | BUG (미구현) | 수정 후 6/6. C의 `/pool`과 B의 재생성 반영 |
| C16 | `cases/extra/session_timeout.json` | BUG (미구현) | 수정 후 6/6. C의 점유 시간 검사 반영 |
| C17 | `cases/extra/multi_attack.json`, `cases/extra/concurrent.json` | 반례 없음 | 기대값과 일치. 과거 판정 근거를 유지하고 현재 회귀검증과 구분 |
| C18 | `cases/extra/reconnect_escape.json` | PAPER | 연결 단위 설계에서 도출한 판단. 원문 3절·4.2절 근거이며 명시적 새 연결 한계 선언으로 쓰지 않음 |
| C19 | `experiments/e3_latency.py`, `cases/fixed/attack.json` 요청 2 | PAPER 범주 + 구현상 관찰 | 원문 2.2절 요구사항 2·7절의 타이밍 탐지 채널. 양 OS E3 본측정 완료. 지연 원인별 기여·판별 성공률 미측정. 과거 bench 값은 본측정에 섞지 않음 |
| C20 | Windows에서 suite·demo 종료 직후 hpsim 프로세스 수 | BUG | C 수정 후 C20 테스트 통과. demo 종료 직후 별도 프로세스 조회도 0개 |
| C21 | `cases/extra/redact_off.json`, `cases/extra/leak_freed.json` | 반례 없음 | 설정에 따른 의도된 노출 |

C11의 점유 중 400은 풀 용량의 SCOPE이고, 조회·재생성 미구현은 BUG다. C11·C12·C15·C16·C20의 전후 수치는 원기록 비교 표를 사용한다. 14주차에 수정 전 코드를 다시 실행한 것으로 쓰지 않는다.

C18·C19 원문 근거와 사람 확인 주체는 [C.md](C.md)에 있다. 이번 취합은 Codex의 자료 대조이며 새 원문 검토나 새 사람 확인을 주장하지 않는다.

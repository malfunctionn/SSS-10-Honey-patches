# 13주차 반례 기록

명세 11.4(반례 목록), 11.5(기록·분류 절차)에 따른 기록이다. 기대 결과는 실행 전에 `scenarios/extra/`로 커밋했다(`bfba290`).

| 항목 | 값 |
|---|---|
| 수정 전 기준 커밋 | `bfba290` (B·C의 13주차 동작 코드 머지 전) |
| 수정 후 기준 커밋 | `638e4e4` (PR #8까지 반영) |
| 수정 전 결과 | `results/before/` (Windows 11, Python 3.14.3, 20개 중 16개 PASS) |
| 수정 후 결과 | `results/after/` (Windows 11, Python 3.14.3, 20개 PASS, 144/144) |
| 실행 명령 | `py -m hpsim.cli suite scenarios/extra --out results/before` (수정 후는 `--out results/after`) |
| 비교 명령 | `py -m hpsim.cli compare results/before/suite.txt results/after/suite.txt` |

분류: **BUG** 명세대로 동작하지 않음 / **SCOPE** 명세가 다루지 않거나 이 구현의 선택에서 생긴 한계 / **PAPER** 원논문도 막지 못함 / **반례 없음** 기대와 같음.

## 반례 표

| 번호 | 입력 | 기대 결과 | 실제 결과 (수정 전) | 분류 | 처리 | 담당 |
|---|---|---|---|---|---|---|
| C01 | `scenarios/freed_session_nofreed.json` | honeypatched 3건 치환, 노출 2 | 일치 (`demo.py` ALL PASS, A 단위 테스트 통과) | 반례 없음 | `nofreed`는 해제 메모리를 보호하지 않는 설정이라 노출이 의도된 결과. 기본값 `on`에서는 노출 0 | A |
| C02 | `tests/test_cx_memory.py::test_fake_value_predictable` | 공개 시드로 계산한 H1 가짜 값이 응답 24~43바이트와 같음 | 일치 (A 단위 테스트 통과) | SCOPE | 결정적 가짜 값은 재현성을 위한 이 구현의 선택(원논문 4.1절은 무작위). 보완: 배포마다 비공개 시드. 공격자의 실제 판별 성공률은 측정하지 않음 | A |
| C03 | `extra/repeat_attack_two_conns.json` | 두 연결의 honeypatched 응답이 같고 노출 0 | 일치 (6/6) | 반례 없음 | | A |
| C04 | `extra/own_token.json` | 128바이트, 4건 치환, 노출 0, 자기 토큰 보존 | 일치 (3/3) | 반례 없음 | | A |
| C05 | `extra/unicode_payload.json` | 6바이트, 포크 없음 | 일치 (3/3) | 반례 없음 | | B |
| C06 | `extra/boundary_plus1.json` | honeypatched 포크, unpatched `hello.`, patched 400 | 일치 (3/3) | 반례 없음 | | B |
| C07 | `extra/len_zero_and_full.json` | 0바이트·16바이트, 포크 없음 | 일치 (6/6) | 반례 없음 | | B |
| C08 | `extra/bad_input.json` | 8개 입력 모두 400 | 일치 (24/24) | 반례 없음 | | B |
| C09 | `extra/internal_path.json`, `extra/internal_path_variants.json` | 표기를 바꾼 내부 경로도 모두 404 | 일치 (3/3, 15/15) | 반례 없음 | | C |
| C10 | `extra/attack_then_normal.json` | 공격 뒤 정상 요청도 decoy, 본문이 unpatched와 같음 | 일치 (6/6) | 반례 없음 | | C |
| C11 | `extra/pool_exhaust.json` | B는 400 `pool_exhausted`, 재생성 뒤 C는 decoy | **불일치** (0/9). `GET /pool`이 404라 `wait_pool` 단계에서 중단 | BUG (미구현) | 수정 후 9/9. C의 `/pool`과 B의 재생성으로 해결. 점유 중 400을 받는 동작은 용량 한계(SCOPE)로 유지 | B |
| C12 | `extra/pool_regen.json` | 반납된 미끼가 재생성되어 다음 공격을 받음 | **불일치** (0/6). `GET /pool` 404 | BUG (미구현) | 수정 후 6/6. B 재생성과 C `/pool` 반영 | B |
| C13 | `extra/pool_zero.json` | 응답이 patched와 같음, `pool_exhausted` | 일치 (9/9) | 반례 없음 | | B |
| C14 | `tests/test_cx_proxy.py::test_c14_decoy_dies_gives_502_and_closes` | 미끼가 죽으면 502 후 연결 종료 | 미실행 | 수정 전 미확인, 수정 후 명세 충족 | 수정 후 해당 테스트 통과. 수정 전 재현 로그가 없어 수정 전후 실측 비교로는 주장하지 않음 | C |
| C15 | `extra/idle_timeout.json` | 유휴 시간 초과 뒤 요청은 끊김, 미끼 복귀 | **불일치** (0/6). `GET /pool` 404 | BUG (미구현) | 수정 후 6/6. C의 `/pool`과 B의 재생성 반영 | C |
| C16 | `extra/session_timeout.json` | 점유 시간 초과 뒤 honeypatched 요청은 끊김 | **불일치** (5/6). 끊기지 않고 응답함 | BUG (미구현) | 수정 후 6/6. C의 점유 시간 검사 반영 | C |
| C17 | `extra/multi_attack.json`, `extra/concurrent.json` | 명세 11.2 표 그대로 | 일치 (6/6, 12/12) | 반례 없음 | | D |
| C18 | `extra/reconnect_escape.json` | 포크 뒤 새 연결은 target이 처리 | 일치 (6/6) | PAPER | 기대대로 동작하지만 공격자가 새 연결로 미끼를 벗어날 수 있음. 원논문도 연결 단위로 처리(3절), 13주차 조교 답변과 같은 분류 | D |
| C19 | `py -m hpsim.cli bench scenarios/attack.json --n 30` | honeypatched ② 중앙값이 unpatched보다 큼 | 일치. 30회씩 2번 측정. 중앙값 unpatched 1.77/1.50ms, patched 1.93/1.67ms, honeypatched 16.49/20.65ms. 최솟값 unpatched 1.20/1.19ms, honeypatched 5.59/5.35ms (`results/bench/attack_before*.txt`). 아래 "C19 측정 메모" 참고 | PAPER | 포크 경로의 추가 왕복(제어 호출 2회, 재전송 1회)이 응답 시간 차로 드러나 미끼 탐지 단서가 됨. 원논문 해당 절 인용 `[확인 필요]` | D |
| C20 | Windows에서 suite·demo 종료 직후 hpsim 프로세스 수 | 0개 | **불일치**. 종료 직후 4개, 1~2초 안에 스스로 종료 | BUG | C 수정 후 C20 테스트 통과. demo 종료 직후 별도 프로세스 조회도 0개 | C |
| C21 | `extra/redact_off.json`, `extra/leak_freed.json` | 명세 11.2 표 그대로 | 일치 (9/9, 3/3) | 반례 없음 | 설정에 따른 의도된 노출 | A |

## C19 측정 메모

같은 조건(Windows 11, Python 3.14.3, 기준 커밋 `e31c3d9`)으로 30회씩 두 번 쟀다.

| mode | 중앙값 (1차/2차) | 최솟값 (1차/2차) | 10ms 초과 횟수 (1차/2차) |
|---|---|---|---|
| unpatched | 1.77 / 1.50ms | 1.20 / 1.19ms | 9 / 11 |
| patched | 1.93 / 1.67ms | 1.21 / 1.17ms | 14 / 11 |
| honeypatched | 16.49 / 20.65ms | 5.59 / 5.35ms | 17 / 19 |

- 세 mode 모두 측정값이 약 1.5ms 근처와 12~17ms 근처의 두 덩어리로 갈린다. 표준편차가 크고 honeypatched 중앙값이 흔들리는 이유다.
- 원인은 확인하지 않았다. Windows 타이머 해상도(약 15.6ms)로 스레드가 늦게 깨어나는 현상을 의심하지만 추정이다.
- 최솟값은 두 번 모두 거의 같다. honeypatched가 unpatched보다 약 4.5배 느리다는 결론은 두 측정에서 모두 유지된다.
- 14주차 E3에서는 중앙값과 함께 최솟값·사분위 범위를 같이 적고, macOS에서도 따로 측정한다.

## 수정 전·후 비교

기준 커밋 `638e4e4`에서 실행했다. 전체 pytest 105개와 추가 사례 144개 판정이 통과했다. 상세 환경과 명령은 `after/NOTES.md`에 기록했다.

| 번호 | 수정 전 | 수정 후 | 수정한 사람·커밋 |
|---|---|---|---|
| C11 | 0/9 | 9/9 | B `f9d20df`, C `4636477` |
| C12 | 0/6 | 6/6 | B `f9d20df`, C `4636477` |
| C14 | 미실행 | 테스트 통과 (수정 전 비교 없음) | C `4636477` |
| C15 | 0/6 | 6/6 | B `f9d20df`, C `4636477` |
| C16 | 5/6 | 6/6 | C `4636477` |
| C20 | 종료 직후 4개 | 종료 직후 0개, C20 테스트 통과 | C `4636477`, B `f9d20df` |

## 검증 범위와 남은 확인

Windows와 macOS 모두 최신 코드에서 추가 사례 전부와 전체 테스트가 통과했고, 두 OS의 `demo.txt`·`suite.txt`는 `ms` 열을 빼면 같다(macOS는 `ee42d56`, 코드는 `638e4e4`와 동일. [after/macos/NOTES.md](after/macos/NOTES.md)).
C14는 수정 후 테스트 결과만 있으며 수정 전 실행 증거는 없다.
C19는 응답 시간 차를 관찰한 결과다. 공격자의 실제 미끼 판별 성공률은 측정하지 않았으며, 원논문 해당 절을 확인하기 전에는 PAPER 분류를 잠정으로 둔다.
기존 C19 측정은 B·C 수정 전 코드의 사전 측정이다. 14주차 최종 실험값과 구분한다.

## 2026-12-03 원논문 근거 보완

위 13주차 표와 측정 수치는 당시 기록으로 보존한다. C가 원문을 검토하고 직접 확인한 내역은 [docs/report_context/C.md](../docs/report_context/C.md)에 있다.

C18은 원논문 3절·4.2절의 연결 단위 설계를 근거로 PAPER를 유지한다. 원논문이 새 연결 이탈을 한계로 명시했다고 쓰지 않는다.
C19의 타이밍 탐지 채널 범주는 원논문 2.2절 요구사항 2와 7절 Deception을 근거로 PAPER로 분류할 수 있다. 따라서 과거 표의 원문 확인 필요는 이 범주에 한해 보완됐다.
우리 구현의 지연 크기·원인은 별도의 구현상 관찰이다. 원인별 기여도와 판별 성공률은 측정하지 않았고, 13주차 값은 여전히 본측정 이전의 사전 측정이다. 원문 확인은 C의 기록에 근거하며 이번 D 취합에서 새 원문 검증을 했다고 주장하지 않는다.

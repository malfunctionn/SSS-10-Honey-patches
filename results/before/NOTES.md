# 수정 전 기록 (13주차 반례, 명세 11.5)

- 기준 커밋: `bfba290` (B·C의 13주차 동작 코드가 머지되기 전. 시스템 코드는 `2ca0329`과 같고, A의 테스트와 D의 runner·시나리오만 추가됨)
- 일시: 2026-11-29
- 환경: Microsoft Windows 11 Home build 26200, Python 3.14.3
- 명령: `py -m hpsim.cli suite scenarios/extra --out results/before`
- 결과: 20개 중 16개 PASS, 4개 FAIL (약 51초)

| 시나리오 | 반례 | 결과 | 원인 |
|---|---|---|---|
| pool_exhaust | C11 | FAIL (0/9) | `GET /pool` 미구현(404)이라 `wait_pool` 실패 |
| pool_regen | C12 | FAIL (0/6) | 위와 같음. 재생성도 미구현 |
| idle_timeout | C15 | FAIL (0/6) | 위와 같음 (`wait_pool` 단계) |
| session_timeout | C16 | FAIL (5/6) | honeypatched 마지막 요청이 끊기지 않고 응답함 (점유 시간 미검사) |

C20 관찰: suite 실행 직후 `python -m hpsim` 프로세스 4개가 남아 있음 (Windows, 작업 관리자 대신 `Get-CimInstance Win32_Process`로 확인).

나머지 16개는 기대값과 일치해 "반례 없음"으로 기록한다. 기대값은 실행 전에 `scenarios/extra/`로 커밋했다.

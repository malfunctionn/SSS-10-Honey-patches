# 13주차 수정 후 Windows 검증

- 검증일: 2026-11-30
- 실행 기준 커밋: `638e4e4620be09f6bd18c3776ad3207955c9d4fb` (PR #8까지 반영)
- 환경: Windows 11 Home, 빌드 26200, Python 3.14.3
- 별도 clone에서 실제 A·B·C·D 모듈을 사용했다.

| 명령 | 결과 | 증거 파일 |
|---|---|---|
| `py demo.py` | 종료 코드 0, ALL PASS, 27/27 | `demo-console.txt`, `demo.txt`, `demo.json` |
| `py -m hpsim.cli suite scenarios/extra --out results/after` | 종료 코드 0, ALL PASS, 20개 시나리오 144/144 | `suite.txt`, `suite.json` |
| `py -m pytest -q -p no:cacheprovider` | 종료 코드 0, 105 passed in 56.48s | `pytest.txt` |
| `py -m hpsim.cli compare results/before/suite.txt results/after/suite.txt` | 종료 코드 1, DIFF (수정 후 결과가 달라진 것을 확인) | `compare.txt` |

pytest는 기존 임시 패키지 경로를 PYTHONPATH로 지정해 사용했다. 런타임 추가 패키지는 없다.
C14 미끼 종료 시 502와 C20 종료 직후 자식 종료 테스트를 포함해 전체 테스트가 통과했다.
demo 종료 직후 Python의 `-m hpsim.*` 프로세스 수를 별도로 조회해 0개임을 확인했다.

수정 전후 JSON을 이름별로 대조하면 실패에서 성공으로 바뀐 시나리오는
idle_timeout, pool_exhaust, pool_regen, session_timeout 네 개다.
고정 사례의 입력과 기대값은 변경하지 않았다.

macOS 재검증은 같은 날 수행했다. 결과는 `macos/NOTES.md`에 있으며 demo·suite 모두 이 Windows 결과와 SAME이다.
AI가 명령 실행과 이 기록 작성을 수행했다. 사람의 별도 검토 여부는 기록하지 않았다.

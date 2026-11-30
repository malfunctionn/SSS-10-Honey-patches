# 13주차 수정 후 macOS 검증

- 검증일: 2026-11-30
- 실행 커밋: `ee42d56` (main). `638e4e4`와 비교해 `hpsim/`, `tests/`, `scenarios/`, `demo.py` 변경 없음(`git diff --stat` 출력 없음)
- 환경: macOS 26.6.2 (빌드 25G83), Apple M4 Pro (arm64)
- Python: 3.9.6 (`/usr/bin/python3`), 3.13.13 (PATH의 기본 `python3`)
- 2.3절 절차대로 작업 폴더가 아닌 새 폴더에 clone해서 실행했다. 다른 설정이나 설치는 하지 않았다.

| 명령 | Python 3.9.6 | Python 3.13.13 | 증거 파일 |
|---|---|---|---|
| `python3 demo.py` | 종료 코드 0, ALL PASS, 27/27, 10.3초 | 종료 코드 0, ALL PASS, 27/27, 10.2초 | `demo-console-py39.txt`, `demo-console-py313.txt`, `demo.txt`, `demo.json` |
| `python3 -m hpsim.cli suite scenarios/extra --out ...` | 종료 코드 0, ALL PASS, 20개 시나리오 144/144, 44.1초 | 종료 코드 0, ALL PASS, 144/144, 43.9초 | `suite-console-py39.txt`, `suite-console-py313.txt`, `suite.txt`, `suite.json` |
| `python3 -m pytest -q -p no:cacheprovider` | 실행 안 함 (pytest 미설치) | 종료 코드 0, 105 passed in 27.58s | `pytest.txt` |

`demo.txt`, `demo.json`, `suite.txt`, `suite.json`은 Python 3.13.13으로 실행한 결과다.

## 비교

| 비교 | 결과 |
|---|---|
| Windows `results/after/demo.txt` vs macOS `demo.txt` | SAME (두 Python 버전 모두) |
| Windows `results/after/suite.txt` vs macOS `suite.txt` | SAME (두 Python 버전 모두) |
| `results/before/suite.txt` vs macOS `suite.txt` | DIFF, 64~83행. Windows의 `results/after/compare.txt`와 같은 줄 (`compare.txt`) |

따라서 13주차 수정 후 코드에서 두 OS의 결과는 `ms` 열을 빼면 같다(2.3절 5단계).

## 남은 프로세스

demo, suite, pytest 종료 후 `ps aux`에서 `python -m hpsim.*` 프로세스는 0개였다.

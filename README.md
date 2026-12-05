# SSS 10조 Honey-patches (honeypatch-sim)

Honey-Patches(Araujo et al., ACM CCS 2014)의 세션 포크 절차를 로컬 프로세스로 모사하는 시뮬레이터입니다. 같은 공격 요청에 대해 미패치(`unpatched`), 일반 패치(`patched`), 허니패치(`honeypatched`) 서버가 어떻게 다르게 반응하는지 보여 줍니다.

구현 명세: [docs/SPEC.md](docs/SPEC.md)

## 최종보고서 안내 (2026-12-05)

Windows·macOS 본측정, 양 OS 독립 대조, 최종보고서 PDF 작성·시각 검증을 완료했다.

- **최종보고서 PDF**: [report/final_report.pdf](report/final_report.pdf) (9쪽)
- 편집 원본·재생성·검증 기록: [report/final_report.md](report/final_report.md), [report/BUILD.md](report/BUILD.md), [report/REVIEW.md](report/REVIEW.md), [report/README.md](report/README.md)
- 근거 취합 및 양 OS 실험 표: [docs/report_context/REPORT_BRIEF.md](docs/report_context/REPORT_BRIEF.md), [results/week14/cross_os/README.md](results/week14/cross_os/README.md), [results/week14/cross_os/verification.json](results/week14/cross_os/verification.json)
- 강의 최종보고서·제출 조건: [docs/week14/FINAL_REPORT_REQUIREMENTS.md](docs/week14/FINAL_REPORT_REQUIREMENTS.md) (개인 회고 PDF는 공개 저장소 제외, 사이버캠퍼스 별도 제출)


## 실행

준비: Python 3.9 이상. 추가 설치는 없습니다.
- Windows: python.org 설치 프로그램으로 설치(설치 화면에서 "Add python.exe to PATH" 선택)
- macOS: 터미널에서 `python3 --version`으로 확인(없으면 python.org에서 설치)

저장소 폴더에서 한 줄 실행:

| OS | 명령 |
|---|---|
| Windows (PowerShell, 명령 프롬프트) | `py demo.py` |
| macOS (터미널) | `python3 demo.py` |

마지막 줄이 `ALL PASS`이면 정상입니다. 결과는 `results/demo.txt`, `results/demo.json`에 저장됩니다.

테스트(선택): `py -m pip install pytest` 후 `py -m pytest` (macOS는 `py` 대신 `python3`)

확인한 환경: Windows 11 / Python 3.14.3, macOS 26.6 (Apple Silicon) / Python 3.9.6, 3.15.2

## 12주차 재현 확인 (Windows, macOS)

명세 2.3절 절차대로, 작성자의 작업 폴더가 아닌 새 폴더에 clone한 뒤 README의 명령 한 줄만 실행했습니다.

| 항목 | Windows | macOS |
|---|---|---|
| 일시 | 2026-11-23 | 2026-11-23 |
| OS | Windows 11 Home (10.0.26200, 빌드 26200) | macOS 26.6.2 (빌드 25G83), Apple M4 Pro (arm64) |
| Python | 3.14.3 (`py` 런처) | 3.9.6 (`/usr/bin/python3`), 3.15.2 (Homebrew `python3`) |
| 실행 커밋 | `9bdd9b2` (main) | `b3c9e1c` (main) |
| 실행 명령 | `py demo.py` (다른 설정이나 설치 없음) | `python3 demo.py` (다른 설정이나 설치 없음) |
| 마지막 줄 | `ALL PASS` (종료 코드 0) | `ALL PASS` (종료 코드 0, 두 Python 버전 모두) |
| 시나리오별 결과 | normal 3/3, attack 9/9, boundary 3/3, freed_session 6/6, freed_session_nofreed 6/6 | 같음 |
| 소요 시간 | 약 12.7초 | 약 2.9초 |
| 남은 프로세스 | 없음. 실행 직후 미끼·target 프로세스가 몇 초 남아 있다가 스스로 종료됨 | 없음 (`ps aux \| grep hpsim`) |
| 결과 비교 | 실행으로 만든 `results/demo.txt`를 저장소에 커밋된 `results/demo.txt`와 `compare` → `SAME` | 같은 방법으로 `compare` → `SAME` (두 Python 버전 모두) |
| 테스트 | `py -m pytest` → 86개 모두 통과 (약 27초) | `python3 -m pytest` → 86개 모두 통과 (약 6초, Python 3.15.2) |

저장소에 커밋된 `results/demo.txt`는 macOS에서 만든 것이고, Windows 결과도 이 파일과 `SAME`이므로 두 OS의 결과는 `ms` 열을 빼면 같습니다(2.3절 5단계).

## 결과 파일과 두 OS 비교

| 파일 | 내용 |
|---|---|
| `results/demo.txt` | 화면에 나온 비교표 그대로 |
| `results/demo.json` | 프록시 이벤트 로그를 포함한 원자료 |

`ms` 열(응답 시간)을 뺀 나머지는 실행할 때마다 같아야 합니다. 다른 PC에서 만든 결과와 비교하려면:

```
python -m hpsim.cli compare results/demo.txt other/demo.txt
```

같으면 `SAME`, 다르면 `DIFF`와 다른 줄 번호를 출력합니다. (Windows는 `python` 대신 `py`)

## 시나리오 하나만 실행

```
python -m hpsim.cli run cases/fixed/attack.json [--mode all|unpatched|patched|honeypatched]
                                              [--redact on|off|nofreed] [--pool N] [--json]
```

| 시나리오 | 내용 |
|---|---|
| `normal.json` | 정상 요청. 세 mode 모두 같은 응답 |
| `attack.json` | 과다 읽기 공격. 미패치는 실제 비밀 노출, 패치는 400, 허니패치는 미끼가 가짜 비밀로 응답 |
| `boundary.json` | 길이가 실제 길이와 같은 경계 요청 |
| `freed_session.json` | 해제 메모리(H3, 종료된 세션 토큰)까지 치환되는지 확인 (redact=on) |
| `freed_session_nofreed.json` | 같은 요청을 해제 메모리 제외(redact=nofreed)로 실행한 반례 |

`normal`, `attack`, `boundary`의 입력과 기대값은 11주차 보고서에 낸 고정 사례라 수정하지 않습니다.

세 고정 사례에는 각 연결의 마지막에 연결을 닫는 `close` 단계를 넣었습니다. runner가 연결 정리가 끝났는지 확인하기 위한 단계이며, 요청 입력과 기대 결과는 11주차와 같습니다. 13주차 조교 답변에 따라 고정 사례 유지 기준에 맞는 것으로 확인했습니다.

## 추가 사례와 반례 (13주차)

고정 사례와 섞이지 않도록 추가 사례는 `cases/extra/`에 따로 둡니다. 파일마다 반례 번호(`"id": "C03"` 등)가 있고, 기대 결과는 실행 전에 커밋했습니다(명세 11.4절).

```
python -m hpsim.cli suite cases/extra --out results/week14/windows/regression/extra      # 폴더 안 시나리오 전부 실행
python -m hpsim.cli compare results/before/suite.txt results/after/suite.txt
python -m hpsim.cli bench cases/fixed/attack.json --n 30               # 요청 ②의 응답 시간, mode별 30회
```

| 파일 | 내용 |
|---|---|
| `results/before/` | B·C의 13주차 수정 전 실행 결과 (`NOTES.md`에 기준 커밋과 환경) |
| `results/after/` | 수정 후 실행 결과 |
| `results/counterexamples.md` | 반례 목록, 분류(BUG / SCOPE / PAPER), 수정 전·후 비교 |
| `results/bench/` | `bench` 측정 결과 (표와 원자료) |

## 13주차 최종 통합 검증

2026-11-30에 기준 커밋 `638e4e4`를 별도 clone하여 Windows 11 Home 빌드 26200, Python 3.14.3으로 실행했다.

| 검증 | 결과 |
|---|---|
| `py demo.py` | ALL PASS, 27/27 |
| 당시 `py -m hpsim.cli suite scenarios/extra --out results/after` | ALL PASS, 20개 시나리오, 144/144 |
| `py -m pytest -q -p no:cacheprovider` | 105개 통과, 56.48초 |
| 종료 직후 hpsim 프로세스 | 0개, C20 테스트도 통과 |
| 수정 전후 suite 비교 | DIFF. idle_timeout, pool_exhaust, pool_regen, session_timeout의 실패가 해결됨 |

수정 후 결과와 환경은 [results/after/NOTES.md](results/after/NOTES.md), 분류와 수정 전후 표는
[results/counterexamples.md](results/counterexamples.md)에 기록했다.
`results/demo.*`는 12주차 기록을 유지하며 이번 실행 결과는 `results/after/demo.*`에 따로 저장했다.

같은 날 macOS에서도 새 폴더에 clone해 실행했다. 실행 커밋은 `ee42d56`이며 `638e4e4`와 코드·시나리오·테스트가 같다.
환경은 macOS 26.6.2 (빌드 25G83), Apple M4 Pro, Python 3.9.6(`/usr/bin/python3`)과 3.13.13이다.

| 검증 | 결과 |
|---|---|
| `python3 demo.py` | ALL PASS, 27/27 (두 Python 버전 모두, 약 10초) |
| 당시 `python3 -m hpsim.cli suite scenarios/extra --out ...` | ALL PASS, 20개 시나리오, 144/144 (두 Python 버전 모두) |
| `python3 -m pytest -q -p no:cacheprovider` | 105개 통과, 27.58초 (Python 3.13.13. 3.9.6에는 pytest 미설치) |
| 종료 직후 hpsim 프로세스 | 0개 |
| Windows 결과와 비교 | `demo.txt`, `suite.txt` 모두 SAME |

macOS 결과와 환경은 [results/after/macos/NOTES.md](results/after/macos/NOTES.md)에 기록했다.
13주차 보고서는 별도로 작성할 예정이다.

## 저장소 구조

```text
demo.py                 설치 없이 실행하는 기본 demo
src/hpsim/              실제 시뮬레이터 모듈
hpsim/__init__.py       루트 -m 실행 호환용 경로 연결
cases/fixed/            normal, attack, boundary 3종
cases/extra/            freed_session 2종과 기존 extra 20종
experiments/            E1~E4 도구
tests/                  단위·통합 테스트
results/                과거 기록과 새 실험 결과
docs/week14/            계획·프로토콜·역할별 지시문
docs/report_context/    역할별 보고서 근거
report/                 최종보고서 PDF(final_report.pdf), 편집 원본, 그림·빌드·검증 기록
```

## 알려진 한계

- 요청 처리 도중의 프로세스 이미지를 옮기는 것이 아니라, 요청 경계의 세션 상태를 옮기고 요청을 다시 실행한다.
- 메모리는 레코드 목록으로 추상화되어 있어, 레코드로 등록되지 않은 사본(예: 로그에 남은 토큰)은 모델에 없다.
- 미끼와 target이 같은 호스트의 프로세스라 격리가 없다. 논문의 컨테이너 격리는 대상이 아니다.
- HTTP만 다루며, 프록시가 HTTP를 해석한다(논문의 프록시는 전송 계층).

## 제안

명세와 다르게 하는 편이 낫다고 생각되는 점은 코드에 반영하지 않고 여기에 적습니다(명세 15절 1번).

- **MAX_BODY 초과 시 연결 닫기 (proxy).** 9.1절은 본문이 `MAX_BODY`를 넘으면 `400 bad request\n`만 정해 두었다. 프록시는 넘친 본문을 읽지 않으므로, 연결을 유지하면 남은 바이트가 다음 요청으로 해석된다. 그래서 400을 보낸 뒤 연결도 닫는다. `Connection: close` 헤더는 보내지 않는다(9.1절 헤더 4개 규칙). 명세에 이 동작을 명시하자고 제안한다.
- **프록시가 직접 만든 응답의 `handled_by` (proxy).** 9.3절은 `handled_by`를 `target`/`decoy`로만 정한다. `/_hp/` 경로의 404와 MAX_BODY 초과의 400은 백엔드를 거치지 않으므로 이벤트에 `handled_by: "proxy"`, `backend: "proxy"`로 적는다. 명세에 이 값을 추가하자고 제안한다.
- **백엔드 호출 실패 (proxy, M4 한정).** 502 응답은 13주차(M6) 범위라, M4에서는 백엔드 호출이 실패하면 응답 없이 연결만 닫고 `status: null` 이벤트를 남긴다. M6에서 `502 bad gateway\n`로 바꾼다.

## 14주차 업무와 보고서 근거

업무 분장은 [docs/week14/PLAN.md](docs/week14/PLAN.md), 실험 규칙은 [PROTOCOL.md](docs/week14/PROTOCOL.md)에 있다.
각 역할의 [LLM 지시문](docs/week14/prompts/)으로 실험 도구와 보고서 근거를 준비한다.
팀원은 [docs/report_context/](docs/report_context/)에 자기 역할의 근거를 올리고, 사용자가 마지막에 최종보고서를 작성한다.
양 OS 본측정은 [FREEZE.md](docs/week14/FREEZE.md)의 같은 동결 커밋에서 완료했다. 최종 수치와 대조는 [양 OS 취합](results/week14/cross_os/README.md)에 있다.

## 14주차 구조 전환 안내

실제 모듈은 src/hpsim, 고정 3종은 cases/fixed, 나머지 22종은 cases/extra에 있다. 루트 hpsim은 기존 python -m hpsim.cli 명령을 설치 없이 유지하는 경로 연결 파일이다. 변경 전 scenarios 경로는 사용하지 않는다.

```text
py demo.py
py -m pytest -q
py -m hpsim.cli suite cases/fixed --out results/week14/windows/regression/fixed
py -m hpsim.cli suite cases/extra --out results/week14/windows/regression/extra
```

Mac에서는 py 대신 python3를 쓴다. 13주차 20개 추가 시나리오 144/144 기록은 그대로다. 새 cases/extra에는 12주차 필수 두 파일도 합쳐 총 22개·156개 판정이 있다. demo는 기존 5개·27개 판정을 유지한다.
현재 경로표와 JSON 바이트 동일성은 docs/week14/MIGRATION.json에 있다. 역사적 results 로그는 다시 쓰지 않는다.

## 팀원 시작 안내

구조 변경과 E1~E4 도구 통합, 코드 동결, 양 OS 본측정을 완료했다. 현재 작업은 취합 자료를 이용한 최종보고서 작성이다.

- A: [새 경로 기준 E1 지시문](docs/week14/prompts/A.md)
- B: [새 경로 기준 E2·E4 지시문](docs/week14/prompts/B.md)
- C: [Mac 실행·원논문 근거 지시문](docs/week14/prompts/C.md)
- 공통 도구: [experiments/README.md](experiments/README.md)
- 현재 근거: [docs/report_context/INDEX.md](docs/report_context/INDEX.md)

E3 pilot 9회는 실행기 확인용으로 보존한다. 본측정 대표값은 양 OS의 phase=main 결과를 사용한다.

## 2026-12-03 본측정 시작 준비 완료

E1~E4 도구가 모두 통합됐고 D 회귀검증 후 [FREEZE.md](docs/week14/FREEZE.md)를 READY로 확정했다. 정확한 코드·프로토콜 전체 해시와 실행 순서는 해당 문서를 따른다. 로컬 FREEZE가 WAITING인 지정 코드 체크아웃도 origin/main의 커밋된 선언을 읽도록 지원한다.

[실험기 안내](experiments/README.md)의 예정 문구를 갱신했고, [근거 색인](docs/report_context/INDEX.md)에 A·B·C 자료와 C18·C19 원문 근거를 연결했다. 과거 결과는 날짜별 보완을 덧붙여 보존했다. 이 준비 검증 이후 C Mac과 D Windows 전체 본측정을 완료했다. 준비 검증 자체를 본측정 수치로 사용하지 않는다.

## 2026-12-03 Windows 본측정 완료

동결 코드 `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`에서 Windows 11·Python 3.14.3으로 회귀검증과 E1~E4 본측정을 순차 실행했다. pytest 114 passed, demo 27/27, extra 156/156이다. E1은 27/27, E2는 9/9, E3는 각 모드 30/30, E4는 30/30 성공했다. E3·E4의 예열 원자료도 보존했다.

환경·명령·관측값·해석은 [Windows 본측정 기록](results/week14/windows/NOTES.md), 원자료와 CSV는 [결과 폴더](results/week14/windows/), 보고서 근거는 [INDEX](docs/report_context/INDEX.md)에 있다. Mac 본측정도 PR #17로 완료됐다. 양 OS 취합을 바탕으로 최종보고서를 작성한다.

# 최종보고서 검증 기록 (`report/REVIEW.md`)

- **검증일**: 2026-12-05
- **수행 주체**: Antigravity (`neon` 모델) — 보고서 작성·빌드·자동 점검·시각 검토·Windows 새 clone 재현 실행 (사람의 별도 최종 검토는 제출 전 사용자 확인 대상)
- **기준 커밋 구분**:
  - 실제 측정 코드·프로토콜 커밋: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`
  - 원자료 취합 기준 `main`: `42e916f59fba00c1bfc4759037148abada5a494e`
  - 보고서 작업 분기 기준 `main`: `704c4b77c6244bd02fe1c41e64bc46bde4d62b93` (`git diff --stat 300f0fb..704c4b7` 기준 실행 코드·입력·기대값·실험기·테스트 변경 0건, 문서·결과 파일만 변경)

---

## 1. 내용·수치·출처·해시 대조

1. **원자료 SHA-256 독립 대조**:
   - `results/week14/cross_os/verification.json` 내 SHA-256 항목 **64/64 일치** (불일치 0건)
   - `results/week14/windows/validation.json` 내 SHA-256 항목 **33/33 일치** (불일치 0건)
   - `results/week14/macos/validation.json` 내 SHA-256 항목 **28/28 일치** (불일치 0건)
   - `docs/week14/MIGRATION.json` 25개 시나리오 JSON **25/25 일치** (불일치 0건)
2. **원자료 통계 재계산 대조**:
   - Windows·macOS의 E1(`raw.json` 27건, `summary.csv` 18행), E2(`raw.json` 9건, `summary.csv` 3행), E3(`raw.json` 99건 = mode별 예열 3 + 본측정 30, `summary.csv` 3행), E4(`raw.json` 33건 = 예열 3 + 본측정 30, `summary.csv` 1행)를 `raw.json`에서 직접 재계산해 `summary.csv` 및 `results/week14/cross_os/README.md`와 대조했다.
   - 모든 `metadata.json`의 `phase=main`, `dirty=false`, `status=complete`, `errors=[]`, `commit=protocol_commit=300f0fb2f2049d4fcd64ecdeb57b732cb55171f5` 일치.
   - 양 OS E1·E2 `summary.csv` LF 정규화 기준 바이트 동일 확인.
   - E3·E4 중앙값·표본 표준편차(분모 n-1)·최소·최대·Q1·Q3·IQR 재계산 값과 CSV 차이 0건.
   - 13주차 `results/bench/`와 14주차 `pilot/`·`readiness/`는 본측정 표에 섞지 않았음.
3. **사실·해석 경계 점검**:
   - 20종 144판정(13주차) vs 22종 156판정(14주차) 차이를 `freed_session` 2종 이동으로 명시.
   - `pytest` 수 변화(105 → 109 → 114)를 테스트 추가 결과로만 서술.
   - E3 측정 구간(요청 시작~본문 수신), 지연 원인별 기여 및 판별 성공률 미측정, OS 성능 우열 비결론 명시.
   - E4 측정 구간(`close` 직전~같은 슬롯 `available` 첫 관측, 10 ms 폴링·종료·기동·READY 포함)과 순수 기동·컨테이너 복원 시간 비동일성 명시.
   - C14 수정 전 로그 부재, C11 용량 `SCOPE`와 미구현 `BUG` 분리, C18 원문 3절·4.2절 설계 도출(`C.md` 근거, 명시적 한계 선언 아님), C19 범주(`PAPER`, 2.2절·7절)와 로컬 관찰 분리 명시.
   - AI 작성·에이전트 실행·사람 직접 확인 분리(C의 원문·Mac 원자료 대조 `2026-12-03 18:10 KST`, A의 WSL pilot 직접 실행만 기록 범위로 기재; Windows 본측정·B의 사람 확인은 미기록 명시; 개인 회고 미포함).
   - 문체 점검: `report/final_report.md` 및 PDF 추출 텍스트에서 `입니다`·`했습니다`·`됩니다`·`였습니다` 검출 **0건** (`~이다/~했다` 통일).

---

## 2. PDF 생성·폰트·텍스트 추출·전 페이지 시각 검토

- **최종 파일**: `report/final_report.pdf` (9쪽, `625,333` 바이트)
- **폰트 포함 여부**: `Malgun Gothic Regular`, `Malgun Gothic Bold`, `Consolas Regular`, `Helvetica` 서브셋 포함 확인 (`fitz` `page.get_fonts()`)
- **텍스트 추출**: 전 페이지 정상 추출 확인 (`22,719`자, 한글 깨짐 0건)
- **클릭 링크**: `315`개 GitHub URI 링크 삽입 확인
- **전 페이지 PNG 시각 검토 이력** (150 DPI PNG를 저장소 밖 임시 폴더로 렌더링해 모든 페이지 직접 육안 확인):
  1. **1차 빌드(9쪽, 15.4 MB)**: 폰트 미서브셋(15.4 MB), 메타데이터 상자 미적용, 표 1·6·8 좁은 헤더 줄바꿈, 그림 1 화살표 라벨 간격 좁음, 그림 2 부제 표기 불일치, 표 4 캡션 고립, 표 5 분할, 9쪽 짧은 꼬리 페이지 및 `code` 배경 번짐 확인 → 모두 수정.
  2. **2차 빌드(8쪽, 625 KB)**: 폰트 서브셋 적용(625 KB), 메타데이터 상자 및 그림 1·2 개선 확인. 표 6 캡션 고립, 표 9 너비 축소, MuPDF의 `page-break-inside: avoid` + `th` 배경색 조합에서 발생하는 잔상 회색 바 발견 → 수정.
  3. **3차 빌드(9쪽, 628 KB)**: `table { width: 523pt }` 지정 시 우측 테두리 미세 잘림과 페이지 나눔 직전 `th` 배경 잔상 원인 특정 → `width: 100%` 복원 및 `th` 배경 제거(`booktabs` 스타일 상·하 굵은 선) 적용, 그림 3·4 높이 조정.
  4. **4차 빌드(9쪽, 622 KB)**: 전 페이지 잔상·잘림 완전 해소 확인. 4쪽 하단에 표 5 머리글 행만 걸치는 문제와 좁은 열 헤더(`상태`, `번호`, `읽기 길이`, `성공/시도`) 줄바꿈 발견 → 4절 시작 페이지 나눔 및 짧은 헤더 `white-space: nowrap` 적용.
  5. **5차 빌드(9쪽, 621,876 B)**: PR #19 병합본 전 페이지 통과 확인.
  6. **6차 최종 빌드(9쪽, 625,333 B, `epoko77-ai/im-not-ai` v2.4.8 윤문 적용 후)**: **1~9쪽 전 페이지 PNG 재열람 완료.**
     - 1쪽: 제목·메타데이터 박스·1절·표 1(전 열 헤더 1줄, 잘림 없음) — PASS
     - 2쪽: 2.1절·표 2(분할 없음)·2.2절·그림 1(라벨 겹침 없음) — PASS
     - 3쪽: 2.2절 흐름·2.3절·표 3(분할 없음) — PASS
     - 4쪽: 3.1절·표 4(분할 없음)·3.2절 4개 사례(불필요한 본문 볼드 제거) — PASS
     - 5쪽: 4.1절·표 5(분할 없음) — PASS
     - 6쪽: 4.2절·표 6(분할 없음, `번호` 1줄)·표 7(반례 C01~C21 전체 1쪽 수용) — PASS
     - 7쪽: 4.3절·표 8(헤더 1줄)·표 9·그림 2 — PASS
     - 8쪽: 4.4절·표 10(`성공/시도` 1줄, 분할 없음)·그림 3·그림 4(OS별 분리 패널 가독성 양호) — PASS
     - 9쪽: 5절·표 11(분할 없음)·5.1절 — PASS

### 2.1 `epoko77-ai/im-not-ai` (`humanize-korean` v2.4.8) 적용 및 게이트 결과

`epoko77-ai/im-not-ai` 스킬의 정량 진단(`prepare_monolith_input.py --genre report`), Phase 2.4 복원 스크립트(`restore_modality.py`, `strip_injected_commas.py --all`, `lexical_layer.py restore`), Phase 2.5 구조 게이트(`verify_gates.py --genre report`)를 `report/final_report.md`에 적용했다(스킬·임시 작업 폴더는 저장소 밖에 격리).

| 항목 | 적용 전 | 적용 후 | 비고 |
|---|---:|---:|---|
| `risk_score` (`risk_band`) | `2` (`low`) | `1` (`low`) | `prepare_monolith_input.py` |
| `ending_comma_rate` (C-11 연결어미 쉼표) | `0.391` (산문 27건) | `0.000` (0건) | 완전 제거 |
| `conclusion_pivot_count` (D-1 `'따라서'`) | `2` | `0` | 완전 제거 |
| `lexical_tell_count` (어휘 점검) | `2` (`함을 보여 준다`) | `0` | 완전 제거 |
| `ending_diversity` | `0.347` | `0.443` | 보고서체(`~이다/~했다`) 유지 |
| `relative_clause_nesting` (A-18) | `9` | `7` | 관형절 중첩 축소 |
| `v2_interference_index` | `0.450` | `0.350` | -22.2% 감소 |
| `verify_gates.py` 4축 판정 | — | `gate: OK — 수렴` (exit 0) | P0 문자율 1.9%, P2 C-8 2→2, P3 golden PASS, P4 터치율 24.0% (76/317), P5 서법 소실 0문장(당위 3→3, 완곡 3→3) |

---

## 3. 임시 새 clone 재현 검증 (Windows 한정)

작업 폴더가 아닌 저장소 밖 임시 디렉터리에 원격 저장소를 새로 clone해 README 명령을 실행했다. 기존 `results/week14/` 본측정 폴더는 덮어쓰지 않았다.

- **실행 환경**: Windows 11 (AMD64), Python 3.14.3 (`py` 런처), 테스트 전용 임시 경로에 `pytest 9.2.0` 격리 설치 (`PYTHONPATH` 사용, 시뮬레이터 런타임 무변경)
- **실행 커밋**: `704c4b77c6244bd02fe1c41e64bc46bde4d62b93` (`300f0fb`와 실행 코드·입력·테스트 동일)
- **실행 결과**:

| 명령 | 결과 | 비고 |
|---|---|---|
| `py demo.py` | 종료 코드 0, `ALL PASS` (5종 27/27) | `cli compare results/week14/windows/regression/demo.txt results/demo.txt` → `SAME` |
| `py -m hpsim.cli suite cases/extra --out <임시경로>` | 종료 코드 0, `ALL PASS` (22종 156/156) | `cli compare results/week14/windows/regression/extra/suite.txt <임시경로>/suite.txt` → `SAME` |
| `py -m pytest -q -p no:cacheprovider` | 종료 코드 0, `114 passed in 65.06s` | 테스트 전용 `PYTHONPATH`만 지정 |
| 종료 직후 `python*` 중 `hpsim` 프로세스 수 | `0`개 | `Win32_Process` 조회 (`Name -like 'python*' -and CommandLine -match 'hpsim'`) |

- **확인 범위 제한**: 위 새 clone 재현은 **Windows 환경에서만** 수행했다. macOS에서의 새 재현은 이번 실행에서 수행하지 않았으며 macOS 본측정 결과는 동결 커밋 `300f0fb`의 기존 기록([results/week14/macos/NOTES.md](../results/week14/macos/NOTES.md))에 근거한다.

---

## 4. 공개 파일 및 PDF 메타데이터 점검

- **검사 대상**: `report/final_report.md`, `report/make_figures.py`, `report/build_report.py`, `report/figures/*.svg`, `report/final_report.pdf`(추출 텍스트 + 메타데이터), `report/BUILD.md`, `report/REVIEW.md`, `report/README.md`, `README.md`.
- **실제 비밀정보(API 키·GitHub 토큰·개인키·`.env`)**: 검출 **0건**. (시뮬레이터 공개 테스트 값 `tok_alice_7f3a9c2e51`, `tok_bob_c41d88e0a7f2`, `tok_8aa31bd77f104c99` 등은 `SPEC.md` 4·5절의 공개 결정적 문자열이며 실제 인증정보가 아니다.)
- **개인정보·개인 PC 절대경로(Windows·macOS 사용자 홈 경로 및 학번 패턴)**: 검출 **0건**.
- **PDF 메타데이터 확인**: `title="SSS 10조 Honey-patches 최종보고서"`, `author="SSS Team 10"`, `creator="report/build_report.py (PyMuPDF)"`, `producer="PyMuPDF"`, 로컬 경로·계정명 없음.
- **비커밋 제외 확인**: 임시 렌더 PNG 폴더, 임시 clone 폴더, `pytest` 임시 설치 폴더, 개인 회고 파일은 모두 저장소 밖에 두어 커밋 대상에 포함하지 않았다.
- **동결 영역 무변경 확인**: `src/`, `hpsim/`, `cases/`, `experiments/`, `tests/`, `results/` 변경 0건.

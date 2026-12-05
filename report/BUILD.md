# 최종보고서 재생성 안내 (`report/BUILD.md`)

`report/final_report.pdf`는 편집 원본 [final_report.md](final_report.md)와 원자료 기반 SVG 그림 4종([figures/](figures/))으로부터 재생성한다. 보고서 생성 의존성은 `report/` 도구 전용으로 격리하며 `src/hpsim/` 런타임(Python 표준 라이브러리 전용)을 변경하지 않는다.

## 1. 파일 구성

| 파일 | 역할 |
|---|---|
| `report/make_figures.py` | 양 OS 본측정 원자료(`results/week14/{windows,macos}/e1~e4/{summary.csv,raw.json}`)에서 벡터 SVG 4종 생성 (Python 표준 라이브러리 전용) |
| `report/figures/fig1_architecture.svg` | 프로세스 계층·세션 포크 경로·메모리 뷰 배치 도식 |
| `report/figures/fig2_e1_e2.svg` | E1·E2 결정적 결과 막대 그래프 (`summary.csv` 기반) |
| `report/figures/fig3_e3_latency.svg` | E3 응답 시간 분포 — Windows / macOS 분리 패널 (`raw.json` 기반) |
| `report/figures/fig4_e4_recycle.svg` | E4 미끼 슬롯 재생성 시간 분포 — Windows / macOS 분리 패널 (`raw.json` 기반) |
| `report/final_report.md` | 보고서 편집 원본 (Markdown) |
| `report/build_report.py` | `final_report.md` + `figures/*.svg` → `final_report.pdf` 빌드 (PyMuPDF `fitz.Story` 사용) |
| `report/final_report.pdf` | 최종 생성 PDF (9쪽, 한글 TrueType 폰트 서브셋 포함) |
| `report/REVIEW.md` | 내용·수치·해시·전 페이지 시각 검토·새 clone 재현·공개 파일 점검 기록 |

## 2. 보고서 전용 의존성

- **그림 생성**: Python 3.9 이상 표준 라이브러리만 필요.
- **PDF 빌드**: `PyMuPDF` (`fitz`, 빌드 확인 버전 `1.24.11`). 시뮬레이터 실행 환경과 분리된 Python 환경(또는 별도 가상환경)에 설치한다.
  ```text
  pip install PyMuPDF
  ```
- **한글 폰트**: 시스템에 설치된 한글 TrueType/OpenType 폰트를 자동 탐색해 서브셋으로 포함한다.
  - Windows: `Malgun Gothic` (`malgun.ttf`, `malgunbd.ttf`) 및 `Consolas` (`consola.ttf`)
  - macOS / Linux 대체 탐색: `AppleSDGothicNeo.ttc`, `NanumGothic.ttf`, `NotoSansCJK-Regular.ttc`

## 3. 재생성 명령

저장소 루트에서 순서대로 실행한다.

```text
python report/make_figures.py
python report/build_report.py
```

전 페이지 시각 검토용 PNG를 저장소 밖 임시 폴더로 뽑으려면 `--render-dir` 옵션을 함께 전달한다(임시 PNG는 저장소에 커밋하지 않는다).

```text
python report/build_report.py --render-dir /tmp/final_report_pages
```

## 4. 빌드 시 자동 적용되는 사항

- `final_report.md`의 저장소 상대경로 링크를 GitHub `main` 기준 클릭 가능한 URI로 변환한다.
- `doc.subset_fonts()`로 사용된 한글·고정폭 글리프만 서브셋 포함해 PDF 크기를 약 622 KB로 유지한다.
- PDF 메타데이터(`title`, `author`, `subject`, `creator`, `producer`)를 명시적으로 설정해 로컬 PC 경로와 사용자 이름이 들어가지 않게 한다.
- 본측정 원자료(`results/week14/`)나 동결 코드(`src/`, `cases/`, `experiments/`, `tests/`)는 읽기 전용으로만 참조하며 수정하지 않는다.

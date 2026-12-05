# 최종보고서

현재 상태(2026-12-05): 최종보고서 PDF 생성, 원자료 해시·통계 대조, 전 페이지 시각 검토, Windows 새 clone 재현 점검을 완료했다.

## 산출물

| 파일 | 설명 |
|---|---|
| [final_report.pdf](final_report.pdf) | SSS 10조 Honey-patches 최종보고서 PDF (9쪽, 한글 폰트 서브셋 포함) |
| [final_report.md](final_report.md) | 보고서 편집 원본 (Markdown) |
| [figures/](figures/) | 양 OS 본측정 원자료 기반 벡터 SVG 그림 4종 (`fig1_architecture.svg`~`fig4_e4_recycle.svg`) |
| [make_figures.py](make_figures.py) | 원자료(`results/week14/`)에서 그림 4종을 재생성하는 표준 라이브러리 스크립트 |
| [build_report.py](build_report.py) | `final_report.md`와 `figures/*.svg`에서 `final_report.pdf`를 빌드하는 보고서 전용 스크립트 |
| [BUILD.md](BUILD.md) | 보고서 재생성 방법 및 격리된 도구 의존성(`PyMuPDF`) 안내 |
| [REVIEW.md](REVIEW.md) | 해시·수치 대조, 전 페이지 시각 검토, Windows 새 clone 재현, 공개 파일·PDF 메타데이터 점검 기록 |

## 수업 제출 주의

GitHub에 최종보고서 PDF를 반영한 뒤에도 팀장은 저장소 링크와 본인 개인 회고 PDF를, 팀원은 본인 개인 회고 PDF를 `2026-12-07 23:59 KST`까지 사이버캠퍼스에 제출해야 한다. 개인 회고 파일은 공개 저장소에 커밋하지 않는다.

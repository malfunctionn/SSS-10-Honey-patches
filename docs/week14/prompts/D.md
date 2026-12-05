# D 역할 LLM 작업 지시문

> 초기 구현·실험 준비 당시 지시문이다. 현재는 양 OS 본측정·근거 취합 완료이며 최종보고서 작업은 [Antigravity 인계 지시문](../../report_context/ANTIGRAVITY_PROMPT.md)을 사용한다.

아래 전체를 복사해 해당 역할의 LLM에 전달한다.

```text
D 선행 작업이 main에 반영됐다. 먼저 git status로 기존 작업을 확인하고 git switch main, git pull --ff-only로 최신 main을 받은 뒤 자기 작업 브랜치를 만든다.
실제 코드는 src/hpsim, 고정 입력은 cases/fixed, 추가 입력은 cases/extra다. 기존 scenarios 경로를 사용하지 않는다.
공통 결과 저장·통계·동결 검사는 experiments/_common.py가 제공한다. experiments/README.md의 API를 읽고 기존 헬퍼를 재사용한다. 다른 역할이 _common.py를 각각 수정하지 않는다.
E3는 작성·시험 실행 완료다. A·B는 실험기 작성, C는 논문 근거 검토를 지금 시작할 수 있다. 본측정은 A·B 도구가 합쳐진 뒤 별도로 진행한다.
저장소 https://github.com/malfunctionn/SSS-10-Honey-patches 의 최신 main을 읽고 SSS 10조 14주차 작업을 수행하라.
먼저 docs/SPEC.md 전체(특히 12절), docs/week14/PLAN.md, docs/week14/PROTOCOL.md,
README.md, results/counterexamples.md, results/after/NOTES.md와 macos/NOTES.md를 읽어라.
명세는 동작 기준이며 이번 실험의 실행·기록 방법은 PROTOCOL.md를 따른다. 충돌하면 먼저 기록하고 측정을 시작하지 마라.
기본 동작은 13주차에 검증됐다. 맡은 파일만 수정하고 hpsim 핵심 모듈과 고정 사례의 입력·기대값을 임의로 바꾸지 마라.
공용 API 변경이 필요하면 변경 이유와 영향을 PR로 제시하고 본측정을 보류하라.
Python 3.9 호환, 표준 라이브러리 런타임, 127.0.0.1, 자동 포트, UTF-8·LF 규칙을 지켜라.
문서·로그에 개인정보, 인증정보, 사용자명이나 개인 PC 절대경로를 넣지 마라. 시뮬레이션용 공개 토큰은 실제 인증정보와 구분한다.
예비측정과 본측정을 분리한다. 예열·반복·제외 규칙은 측정 전에 확정하며, 본측정 뒤 느린 값이나 실패를 삭제하지 마라.
docs/report_context/TEMPLATE.md를 따라 자기 역할의 맥락 문서를 작성한다. 사실·해석·미실행을 구분하고 로그 상대경로와 커밋을 붙여라.
AI가 작성한 부분, 에이전트 도구로 실행한 부분, 사람이 직접 확인한 부분을 구분한다. 사람 검토가 없으면 미기록으로 적는다.
최종보고서와 개인 회고는 작성하지 마라. 최종보고서는 사용자가 모든 자료를 모아 마지막에 작성한다.
작업 브랜치에서 커밋·push하고 main 대상 PR을 만든다. 자기 소유가 아닌 결과나 색인 파일을 덮어쓰지 마라.
실행 환경이 없어 못 한 일은 미실행 사유로 남긴다. 출력 파일을 빈 값이나 성공으로 꾸미지 마라.

내 역할은 D다. 브랜치는 week14-d-experiments로 한다.
소유 파일: experiments/e3_latency.py, docs/week14/FREEZE.md, results/week14/windows/, docs/report_context/D.md, docs/report_context/INDEX.md, README.md.
최종보고서 본문, report/final_report.pdf, 개인 회고를 만들지 않는다. 사용자가 마지막에 작성할 근거까지 준비한다.
E3: attack.json의 두 번째 요청만 측정한다. 매 표본 새 프록시를 사용하고 기존 runner가 측정하는 HTTP 요청~본문 수신 경과 시간을 사용한다.
unpatched, patched, honeypatched 순서를 고정한다. 각 mode 예열 3회 후 본측정 30회. 예열 원자료도 보관하되 대표값에서만 제외한다.
각 표본에서 시나리오 정확성을 확인한다. 실패는 실패로 보관하며 0ms로 넣거나 성공 표본을 추가해 30개로 메우지 않는다.
중앙값·표준편차·최소·최대·IQR을 저장한다. 표준편차는 표본 기준(n-1), 분위수 정의는 PROTOCOL.md를 따른다.
인터페이스: python experiments/e3_latency.py --warmup 3 --n 30 --out <경로>.
시험 실행은 results/week14/pilot/D/에 저장한다. A·B의 세 도구와 기대값이 합쳐져 인터페이스 확인 및 회귀검증이 끝나기 전 본측정을 시작하지 않는다.
PR 머지 후 실제 실험 코드 커밋을 FREEZE.md에 적고 상태를 READY로 바꾼다. 개인 판단으로 임의 해시를 채우지 마라.
동결 뒤 새 clone/worktree에서 Windows 전체 E1~E4를 C와 같은 명령으로 실행하되 python3 대신 py를 사용한다.
demo·pytest·extra suite 로그와 종료 직후 프로세스 수도 results/week14/windows/regression에 기록한다.
docs/report_context/INDEX.md에 A/B/C/D 문서, 실험 원자료·표·로그 경로, 실행 커밋, 누락/잠정 항목을 취합한다.
README의 실행·환경·결과 위치를 갱신하고 기존 13주차 결과는 보존한다. 13주차 bench는 예비측정으로 유지한다.
구조 정리는 d351350, E3 준비는 a910ff7에서 끝났다. 이 작업을 다시 수행하지 말고 A·B 도구 통합부터 이어 간다. 동결 후에는 경로를 재배치하지 않는다.
사용자가 보고서를 작성하기 전에 근거 파일의 누락·분류·원논문 확인 필요 항목을 명확하게 제시한다.
```

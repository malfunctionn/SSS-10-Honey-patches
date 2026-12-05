# A 역할 LLM 작업 지시문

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

내 역할은 A다. 브랜치는 week14-a-e1로 한다.
소유 파일: experiments/e1_redaction.py, experiments/expected/e1.json, docs/report_context/A.md.
E1: honeypatched, pool=2를 고정하고 cases/fixed/attack.json, cases/extra/freed_session.json, cases/extra/leak_freed.json을 각각 on/off/nofreed로 실행한다.
기대값은 실행 전에 명세의 바이트 배치·치환 규칙으로 계산해 expected/e1.json으로 저장한다. 설정을 바꿀 때 기존 시나리오 expect를 수정하지 않는다.
기존 runner.run_mode 등의 공개 API로 관찰하고, 매 실행의 leaked·redacted·status·처리 주체를 사전 기대값과 대조한다.
9개 조건을 각 3회, 총 27회 실행한다. 모든 mode를 실행하는 실험이 아니며 3 mode 비교로 바꾸지 마라.
공통 인터페이스: python experiments/e1_redaction.py --repeat 3 --out <경로>.
실행 폴더와 관계없이 저장소 경로를 찾게 한다. 결과 파일 형식은 PROTOCOL.md를 따른다.
시험 실행은 results/week14/pilot/A/에만 저장한다. Windows·Mac 공식 본측정은 D·C가 동결 커밋에서 맡는다.
A.md에 on/off/nofreed 차이, 자기 토큰 제외, freed 레코드 영향, 공개 시드 예측 한계, 원논문과의 차이와 출처를 적는다.
사용 가능한 기존 A 기록은 재사용하되 실제로 확인한 범위를 분리한다. PR에 D가 실행할 명령과 남은 항목을 적어라.
```

# C 역할 LLM 작업 지시문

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

내 역할은 C다. 브랜치는 week14-c-macos로 한다.
소유 파일: results/week14/macos/, docs/report_context/C.md. src/hpsim/proxy.py는 새 버그 근거가 없는 한 수정하지 않는다.
도구 대기 중에는 C18 연결 단위 처리와 C19 타이밍 차 분류의 원논문 근거를 먼저 검토한다.
로컬 재전송·로그·복원 때문에 생긴 시간을 원논문 한계로 단정하지 마라. 원문을 확인하지 못하면 출처 확인 필요 또는 잠정으로 둔다.
docs/week14/FREEZE.md의 상태가 READY이고 COMMIT이 기입된 뒤 해당 커밋으로 새 clone/worktree를 만든다.
도구·핵심코드·시나리오가 동결 커밋과 같은지 확인하고 기록한다. 결과용 브랜치 HEAD가 아니라 실제 실행 커밋을 metadata에 적는다.
Mac에서 실제 사용할 Python 버전 하나를 먼저 정하고 전체 실험을 그 버전으로 실행한다. Windows 결과를 Mac 결과로 복사하지 마라.
python3 demo.py, python3 -m pytest -q, python3 -m hpsim.cli suite cases/extra --out results/week14/macos/regression을 실행해 로그를 남긴다.
순차 실행 명령:
python3 experiments/e1_redaction.py --repeat 3 --out results/week14/macos/e1
python3 experiments/e2_pool.py --repeat 3 --out results/week14/macos/e2
python3 experiments/e3_latency.py --warmup 3 --n 30 --out results/week14/macos/e3
python3 experiments/e4_recycle.py --warmup 3 --n 30 --out results/week14/macos/e4
다른 실험이나 부하 작업을 병렬 실행하지 않는다. 원자료·실패·환경·명령·종료 후 프로세스 수를 저장한다.
각 출력에 notes.md를 작성하고 C.md에 4종 결과 요약, 프로세스 정리, 원논문 근거 검토 결과, 한계와 증거 경로를 모은다.
Windows와 같은지 결정적 출력만 비교한다. 응답 시간은 OS별로 해석한다. 없는 도구를 임의로 바꾸지 말고 대기 사유를 기록한다.
```

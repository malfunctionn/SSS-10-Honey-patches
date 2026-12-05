# Antigravity neon 최종보고서 작성 지시문

Antigravity에서 neon 모델을 선택하고 아래 코드 블록 전체를 붙여 넣는다. 이 문서가 모델 선택이나 새 세션 생성을 대신하지는 않는다. 저장소 근거로 PDF 작성부터 검증·GitHub 반영까지 수행하는 지시문이다.

```text
SSS 10조 Honey-patches 최종보고서를 작성·검증하고 GitHub main에 반영하라. Antigravity에서 선택한 neon 모델로 수행한다.

저장소: https://github.com/malfunctionn/SSS-10-Honey-patches
시작 근거: https://github.com/malfunctionn/SSS-10-Honey-patches/blob/main/docs/report_context/REPORT_BRIEF.md
강의 조건: https://github.com/malfunctionn/SSS-10-Honey-patches/blob/main/docs/week14/FINAL_REPORT_REQUIREMENTS.md
근거 색인: https://github.com/malfunctionn/SSS-10-Honey-patches/blob/main/docs/report_context/INDEX.md
양 OS 취합: https://github.com/malfunctionn/SSS-10-Honey-patches/blob/main/results/week14/cross_os/README.md
독립 검증: https://github.com/malfunctionn/SSS-10-Honey-patches/blob/main/results/week14/cross_os/verification.json

1. 준비와 읽을 자료
기존 checkout이 있으면 git status로 사용자 작업을 보존하고, 없으면 공개 저장소를 clone한다. 최신 origin/main을 fetch해 확인하고 report/final-week14 브랜치를 만든다. 같은 이름이 있으면 상태를 확인하거나 충돌하지 않는 이름을 사용한다. reset·clean·force push로 사용자 작업을 지우지 마라.
먼저 REPORT_BRIEF.md, INDEX.md, COUNTEREXAMPLES_FINAL.md, FINAL_REPORT_REQUIREMENTS.md를 모두 읽어라. 이어 docs/SPEC.md 전체, docs/week14/FREEZE.md·PROTOCOL.md, docs/report_context/A.md~D.md, results/week14/windows/NOTES.md와 macos/NOTES.md, results/counterexamples.md와 results/after/NOTES.md를 읽어라. 숫자는 metadata·raw.json·summary.csv와 대조하라. 이전 역할 지시문은 준비 당시 기록이며 이번 보고서 범위는 이 지시문을 따른다.

2. 확정 사실과 작업 범위
양 OS 본측정은 완료됐다. 실제 측정 코드 COMMIT과 PROTOCOL_COMMIT은 모두 300f0fb2f2049d4fcd64ecdeb57b732cb55171f5다. 취합 원자료 기준 main은 42e916f59fba00c1bfc4759037148abada5a494e이며 결과·문서 커밋과 측정 커밋을 구분한다. 최신 main이 바뀌면 변경이 문서·결과인지 실행 코드인지 읽고 확인한다. 동결 코드·입력·기대값·실험기·기존 원자료는 수정하지 않는다. 본측정 재실행을 임의로 시작하거나 덮어쓰지 않는다.
양 OS 모두 pytest114, demo27/27, extra22종156/156, E1 27/27, E2 9/9, E3 mode별30/30, E4 30/30이다. E3는 예열 포함99개, E4는33개다. E1·E2 CSV는 같고 demo·suite는 ms를 제외하면 SAME이다. 실패0이며 사후 느린 값 제외가 없다. 상세 수치는 cross_os와 원자료를 따른다.
13주차 bench·14주차 pilot·readiness는 본측정 표에 섞지 않는다. 20종144판정과22종156판정의 차이는 freed_session 두 사례의 경로 이동이며 MIGRATION.json에25개 JSON의 바이트 보존 기록이 있다.

3. 보고서 내용과 문체
강의는 목차·분량 자유이며 다음 권장 내용5가지를 모두 포함한다.
- 문제와 핵심 아이디어: 원논문, 같은 입력의 unpatched/patched/honeypatched
- 구현과 설계: 실제 src 구조와 메모리·스냅샷·포크·풀·프록시·runner 흐름, 대체 요소와 이유
- AI 활용과 어려움: 구체 요청·확인·수정 사례, AI 작성·에이전트 실행·사람 확인 구분
- 테스트와 실험: 고정·추가 사례, 수정 전후, 반례21항목, E1~E4 양 OS 표·분포·해석
- 원논문과의 차이·한계: 모델 메모리·공개 시드·로컬 프로세스·HTTP 재전송·풀 용량·연결 단위·타이밍 채널
한국어 보고서체(~이다/~했다)를 사용하고 ~입니다/~했습니다와 섞지 마라. 상투적인 칭찬·교훈·홍보 문장 없이 입력·관측·근거로 써라. 제목은 'SSS 10조 Honey-patches 최종보고서'로 하고 학번·개인 PC 경로를 넣지 않는다. neon은 모델 이름이다. 읽기 좋은 흰 바탕과 절제된 표·도식으로 구성한다.
표·그림에는 단위·횟수·예열·실패·출처를 붙이고 핵심 주장마다 저장소 상대경로나 GitHub 링크를 연결한다. raw 기반 그림은 생성 소스와 원자료 경로를 보존한다. 시간 분포는 OS별 별도 패널로 제시하고 OS 성능 순위·속도 배수 경쟁으로 결론내리지 않는다.
E3는 요청 시작부터 본문 수신까지이며 지연 원인별 기여·공격자 판별 성공률은 미측정이다. E4는 close 직전부터 같은 슬롯 available 첫 관측까지다. 반납·종료·기동·READY·10ms 폴링을 포함하며 순수 기동 시간이나 원논문 컨테이너 복원 시간이 아니다.
C18은 3절·4.2절 설계에서 도출한 PAPER 판단이며 원문이 새 연결 이탈을 한계로 명시했다고 쓰지 않는다. C19 채널 범주는2.2절·7절, 로컬 크기·원인은 구현상 관찰로 분리한다. C14는 수정 전 로그가 없어 전후 실측 비교로 쓰지 않는다. 작은 풀 용량 SCOPE와 재생성·조회 미구현 BUG를 구분한다. 상세 직접 인용이 필요하면 원문을 열어 절을 검증하고, 새로 확인하지 않은 원문 검토는 C.md 기록에 근거했다고 쓴다.
AI 실행을 사람 직접 실행으로 바꾸지 마라. C의 원문 검토·Mac 원자료 대조(2026-12-03 18:10 KST), A의 WSL pilot 직접 실행은 기록된 범위로만 쓴다. Windows 본측정 사람 직접 확인은 미기록이다. 개인 회고나 느낀 점을 지어내지 않는다.

4. 실제 PDF와 검증
report/final_report.pdf를 실제로 생성하고 편집 원본(md/html 등)과 재생성 방법을 report/BUILD.md에 보존한다. 필요한 그림 소스·보고서 생성 파일만 함께 둔다. 생성 도구 의존성은 보고서 전용으로 격리하고 시뮬레이터 런타임을 바꾸지 않는다.
한글 폰트 포함 여부와 텍스트 추출을 확인한다. PDF 모든 페이지를 PNG로 렌더링해 직접 읽고 잘린 표·겹침·빈 페이지·한글 깨짐·읽기 어려운 그래프를 수정해 다시 렌더링한다. 생성만 하고 검증했다고 쓰지 않는다. 도구가 없으면 사용 가능한 도구를 설치·활용해 PDF까지 만들고 해결되지 않는 제약은 실제 상태로 남긴다. 초안만 만들고 완료했다고 쓰지 않는다.
report/REVIEW.md에 내용·수치·출처·전 페이지 시각 검토·재현·공개 파일 점검의 실제 결과를 적는다. cross_os/verification.json의 파일 해시를 대조한다. PDF 생성 후 README와 report/README.md를 실제 완료 상태와 PDF 링크로 갱신한다.

5. 최종 재현과 공개 파일 확인
임시 새 clone에서 README대로 demo·pytest·extra suite를 실행하고 명령·OS·Python·커밋·결과를 REVIEW.md에 남긴다. 기존 본측정 폴더를 덮어쓰지 않는다. 자신의 OS 확인을 다른 OS의 새 확인으로 확대하지 않는다. 실제 hpsim 잔류 프로세스도 확인한다.
실제 API 키·인증 토큰·비밀번호·.env·학번·개인 PC 절대경로가 변경 파일과 PDF 메타데이터에 없는지 확인한다. 시뮬레이션 공개 토큰은 실제 비밀과 구분한다. 개인 회고·임시 렌더 이미지·환경 캐시는 커밋하지 않는다. 검증 안 한 항목을 PASS로 쓰지 않는다.

6. GitHub 반영
보고서·편집 원본·생성 및 검증 기록·관련 README만 명시적으로 add하고 diff를 검토한다. 실행 코드·실험기·입력·기대값·원자료 변경이 없는지 확인한다. 실제 AI 작성·실행 범위와 검증을 커밋·PR 설명에 기록한다. 브랜치를 push하고 main 대상 PR을 만들어 검증·충돌 확인 후 main에 반영한다.
반영 후 원격 report/final_report.pdf가 실제 읽을 수 있는 PDF인지, README 링크가 맞는지 확인한다. 완료 응답에 main 커밋·PR·PDF 링크·검증·남은 미확인 사항을 적는다. 인증·권한이 막히면 PDF 작성·로컬 검증·커밋까지 끝낸 뒤 정확히 어느 게시 단계가 막혔는지 보고한다. push·merge를 못 했는데 완료라고 쓰지 않는다.

7. 수업 제출
GitHub 업로드 이후에도 팀장은 저장소 링크와 본인 회고 PDF, 팀원은 본인 회고 PDF를 2026-12-07 23:59 KST까지 사이버캠퍼스에 제출해야 한다. 개인 회고는 저장소에 넣지 않는다. 이 지시문은 사이버캠퍼스 제출이나 개인 회고를 대신하지 않으며 GitHub 업로드를 수업 제출 완료라고 보고하지 않는다.
```

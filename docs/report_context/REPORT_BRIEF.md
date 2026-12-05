# SSS 10조 최종보고서 작성용 근거

2026-12-05 기준 도구 통합·회귀검증·동결·양 OS 본측정·근거 취합을 완료했다. 이 문서는 보고서 작성용 근거 묶음이다. PDF 작성·시각 검증·GitHub 업로드는 다음 실행에서 수행한다.

## 저장소와 기준

- 저장소: https://github.com/malfunctionn/SSS-10-Honey-patches
- 실제 측정 코드·프로토콜: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`
- 원자료 취합 기준 main: `42e916f59fba00c1bfc4759037148abada5a494e` (Mac PR #17 포함)
- [근거 색인](INDEX.md), [양 OS 취합](../../results/week14/cross_os/README.md), [독립 검증 JSON](../../results/week14/cross_os/verification.json)
- [강의 최종 요구사항](../week14/FINAL_REPORT_REQUIREMENTS.md): PDF는 report/final_report.pdf, 마감은 2026-12-07 23:59 KST

측정 커밋의 FREEZE가 WAITING인 것은 선언 문서가 코드 뒤 커밋에 있기 때문이다. 보고서 작성 때문에 동결 코드·기대값을 바꾸거나 본측정을 반복할 필요는 없다. 측정 커밋과 결과·문서 업로드 커밋은 구분한다.

## 1. 문제와 핵심 아이디어

논문은 Araujo·Hamlen·Biedermann·Katzenbeisser, “From Patches to Honey-Patches: Lightweight Attacker Misdirection, Deception, and Disinformation”, ACM CCS 2014, DOI 10.1145/2660267.2660329다. 원문은 [논문 PDF](https://personal.utdallas.edu/~hamlen/araujo14ccs.pdf)에서 확인한다. 상세 주장은 직접 읽은 절이나 저장소에 기록된 검토 범위로 한정한다.

과다 읽기 공격에 비밀을 노출하는 unpatched, 요청을 거절하는 patched, 공격 세션을 가짜 비밀을 가진 미끼로 보내는 honeypatched를 같은 입력으로 대조한다. 로컬 프로세스로 세션 포크·상태 복원·비밀 치환을 검증하는 시뮬레이터다. 실제 Heartbleed 취약 서버나 컨테이너 격리를 구현한 것으로 쓰지 않는다.

근거: [SPEC](../SPEC.md) 1·7~9절, [고정 attack 입력](../../cases/fixed/attack.json), 양 OS regression/demo.json의 요청 2. 보고서에서는 원자료의 상태·처리 주체·노출값을 읽어 보호 전후를 설명한다.

## 2. 구현과 설계

실제 모듈은 src/hpsim, 루트 hpsim은 설치 없이 -m 실행을 유지하는 경로 연결이다. cases/fixed는 normal·attack·boundary 3종, cases/extra는 22종이다. demo는 고정 3종과 freed_session 두 사례를 더해 5종·27판정이다. 25개 JSON의 경로 이전과 바이트 동일성은 [MIGRATION](../week14/MIGRATION.json)에 있다.

흐름은 클라이언트 → 프록시 → target, 공격 감지 → 풀 획득 → 스냅샷·치환·복원 → 같은 요청의 미끼 재전송 → 연결 유지다. 실제 프로세스 이미지 중간 상태 대신 요청 경계의 JSON 상태를 옮긴다. Record·Heap·Session 모델에서 자기 세션 토큰을 보존하고 다른 사용자의 민감 레코드를 정책에 따라 치환한다.

구조도와 API 설명은 src/hpsim의 memory.py·honeypatch.py·pool.py·proxy.py·server.py·runner.py와 SPEC 전체에 근거한다. 표준 라이브러리 런타임, 루프백·자동 포트, 양 OS 공통 규칙을 사용한다. pytest는 테스트 의존성이다. Python 3.9 호환 요구와 실제 Windows 3.14.3·Mac 3.13.13 실행을 구분한다.

## 3. AI 활용과 어려웠던 점

[A](A.md)·[B](B.md)·[C](C.md)·[D](D.md)의 기록으로 AI 초안·에이전트 실행·사람 직접 확인을 분리한다. Windows 실행·취합은 Codex, Mac 실행은 Claude Code다. C는 원문 해당 절과 2026-12-03 18:10 KST의 Mac 원자료 대조를 직접 했다고 기록했다. A의 WSL pilot 직접 실행은 양 OS 본측정 직접 실행과 다르다. Windows 본측정의 사람 직접 확인은 미기록이다.

기술적 수정 사례는 다음 근거를 연결한다.

- C02 H1 응답 위치를 24~43바이트로 정정한 명세·테스트·반례 기록
- E2·E4를 풀 API·정상 GET 테스트 백엔드 pilot에서 실제 프록시·attack 요청 2로 바꾼 PR #14
- 코드 뒤 READY 선언을 origin/main에서 읽고 실행·프로토콜 전체 해시를 검사하도록 고친 PR #15. 실험 조건 변경이 아님
- 풀 조회·재생성·점유 시간·Windows 프로세스 잔류의 수정 전후 기록. C14는 수정 전 로그가 없어 전후 비교로 쓰지 않음

개인이 느낀 점·배운 점은 자료가 없으면 지어내지 않는다. 기술적 AI 활용 기록과 개인 회고를 구분한다.

## 4. 테스트와 실험

최종 표는 [cross_os](../../results/week14/cross_os/README.md)를 사용하고 metadata·raw·CSV로 대조한다. [verification.json](../../results/week14/cross_os/verification.json)에 기준 커밋·표본 수·독립 대조·원자료 SHA-256이 있다.

| 항목 | Windows | Mac |
|---|---|---|
| pytest | 114 passed | 114 passed |
| demo | 5종 27/27 | 5종 27/27 |
| extra | 22종 156/156 | 22종 156/156 |
| E1 | 27/27, 요청 54건 기대값 일치 | 동일 |
| E2 | 9/9 | 동일 |
| E3 | mode별 예열 3·본측정 30, 총 99개 | 동일 |
| E4 | 예열 3·본측정 30, 총 33개 | 동일 |
| 실패 | 예열·본측정 모두 0 | 동일 |

E1·E2 CSV는 같고 demo·suite는 ms를 제외하면 SAME이다. E1 공격 요청의 leaked/redacted는 다음과 같다. 각 세 반복과 양 OS에서 같다.

| 입력 | on | off | nofreed |
|---|---:|---:|---:|
| attack 요청 2 | 0/4 | 2/0 | 0/3 |
| freed_session 요청 2 | 0/5 | 5/0 | 2/3 |
| leak_freed 요청 1 | 0/4 | 3/0 | 1/3 |

redacted는 스냅샷 치환 레코드 수이며 응답 속 가짜 값 수가 아니다. leaked는 자기 토큰을 제외한 다른 사용자의 등록된 비밀 수다. off/nofreed의 노출은 해당 정책의 기대 결과다.

E2는 pool=0/1/2에서 세 연결을 유지한 한 시도의 배정/400 건수가 0/3, 1/2, 2/1이다. 200은 fork_result=ok, 400은 pool_exhausted이며 leaked=0이다. 조건별 3회 모두 같다. 작은 풀 용량 부족(SCOPE)을 재생성 버그와 구분한다.

E3 중앙값(ms)은 Windows unpatched 13.307, patched 13.190, honeypatched 34.290이다. Mac은 0.496, 0.504, 2.057이다. E4 중앙값(ms)은 Windows 375.837, Mac 51.329다. 표준편차·범위·IQR은 cross_os와 CSV에 있다. CPU·OS·Python이 달라 OS 성능 순위·속도 배수 경쟁으로 해석하지 않는다. 그림이 필요하면 OS별 mode 분포를 별도 패널로 그린다.

E3는 공격 요청 시작~본문 수신, E4는 close 직전~같은 슬롯 available 첫 관측이다. E4에는 반납·종료·기동·READY·10ms 폴링이 포함된다. 모든 예열을 보존하고 집계에서만 제외했으며 느린 값의 사후 제거·대체는 없다. 원인별 기여나 공격자 판별 성공률은 미측정이다.

13주차 extra 20종144판정과 현재22종156판정의 차이는 freed_session 두 파일의 이동이다. pytest는 13주차105개, E3 준비 후109개, 동결 검증5개 추가 후114개다. 수 증가를 모두 보안 성능 개선이라고 쓰지 않는다.

[최종 반례 21항목](COUNTEREXAMPLES_FINAL.md)은 [원래 반례 표](../../results/counterexamples.md)와 results/before·after에서 전후 근거를 연결한다. 13주차 bench·14주차 pilot·readiness를 본측정 성능 표에 넣지 않는다.

## 5. 원논문과의 차이와 한계

| 대체 요소 | 구현 선택 | 영향·근거 |
|---|---|---|
| 프로세스 체크포인트 | 요청 경계 JSON 상태와 재전송 | 임의 시점 전체 메모리·스레드 복원 아님. SPEC 7·13절 |
| 메모리 치환 | 등록 레코드만 처리 | 미등록 사본·로그 비밀은 모델 밖. SPEC 5·13절 |
| 컨테이너 격리 | 같은 호스트의 로컬 미끼 프로세스 | LXC·CRIU 격리·탈출 방어 검증 아님 |
| 가짜 값 생성 | 공개 시드·결정적 값 | C02 SCOPE, 예측 가능 |
| 프록시 | HTTP 해석·재전송 | 전송 계층 프록시와 다름. 지연 기여 분해 미측정 |
| 풀 크기 | 0/1/2 | C11 용량은 SCOPE, 조회·재생성 미구현은 BUG |
| 연결 단위 | 새 연결은 target 가능 | C18 PAPER, 3절·4.2절 설계에서 도출 |
| 타이밍 채널 | 로컬 포크 지연 관측 | C19 범주는 2.2절·7절, 크기·원인은 구현상 관찰 |

C18·C19 원문 확인은 C.md 기록에 근거한다. 새 연결 이탈을 원논문이 한계로 명시했다고 쓰지 않는다. 루프백에도 스케줄링·시스템 부하 잡음은 있다. 지연 차이가 곧 판별 성공을 뜻하지 않으며 원논문의 약0.25초 redaction 지연을 재현했다고 쓰지 않는다. 원문 세부 비교는 직접 확인한 절만 인용한다.

## 작성·검증·업로드 완료 조건

한국어 보고서체(~이다/~했다)로 쓰고 단위·횟수·예열·실패·출처를 표에 붙인다. 핵심 주장에 입력·로그·표 경로를 제시한다. 한글 폰트를 포함해 PDF 전 페이지를 렌더링하고 잘림·겹침·깨짐을 고친다.

산출물은 report/final_report.pdf와 편집 원본(md/html 등), BUILD.md, REVIEW.md를 권장한다. 새 clone README 재현과 공개 파일 점검은 실제 수행한 것만 기록한다. 인증정보·학번·개인 PC 경로·개인 회고는 공개 저장소에 넣지 않는다. 시뮬레이션 공개 토큰은 실제 인증정보와 구분한다.

보고서 관련 파일만 브랜치에서 커밋·push·PR로 올리고 main 반영 후 PDF와 README 링크를 확인한다. 그 뒤 팀장은 저장소 링크·본인 회고, 팀원은 본인 회고를 사이버캠퍼스에 제출해야 한다. GitHub 업로드로 수업 제출까지 완료됐다고 쓰지 않는다.

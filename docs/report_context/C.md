# C 역할 근거: macOS 본측정과 C18·C19 원논문 검토

상태: **원논문 검토 완료, macOS 본측정 완료(2026-12-03 17:59~18:03 KST).** D가 `docs/week14/FREEZE.md`를 `STATUS: READY`, `COMMIT: 300f0fb`로 선언한 뒤 그 커밋에서 회귀검증과 E1~E4를 한 번씩 실행했다. 재실행은 없다. 상세는 [results/week14/macos/NOTES.md](../../results/week14/macos/NOTES.md).

## 맡은 범위와 실제 기여

- 역할: C (macOS E1~E4 본측정, 회귀검증·종료 프로세스 확인, C18·C19 원논문 근거 검토)
- 소유 파일: `results/week14/macos/`, `docs/report_context/C.md`
- 브랜치: `week14-c-macos`. PR #13(원논문 검토와 당시 대기 사유), PR #17(macOS 본측정 및 사람 대조 기록) 모두 main 반영 완료.
- B 소유 E2·E4 도구의 본측정 준비 수정: B 동의를 받아 C가 수행 (브랜치 `week14-c-b-tools-main`, PR #14). `--phase main` 허용, 실제 `hpsim.proxy`와 `cases/fixed/attack.json` ② 공격 사용. 상세는 [B.md](B.md)의 「C의 도구 수정」.
- 다른 역할과 구분: E1 도구는 A, E2·E4 도구는 B, E3 도구와 FREEZE는 D가 소유한다. C는 그 도구를 수정하지 않고 실행만 한다. `src/hpsim/proxy.py`는 수정하지 않았다.

## 실행 기준과 환경

| 항목 | 값 |
|---|---|
| 실제 측정 코드 커밋 | `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5` (FREEZE COMMIT, GitHub 전체 새 clone의 detached checkout, 실행 전 clean) |
| 프로토콜 커밋 | `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5` (FREEZE PROTOCOL_COMMIT과 일치) |
| READY 선언을 읽은 main | `b4a3223c6db469cc3e20a828883e2fd8ce0f1263` (metadata `freeze_manifest_commit`) |
| 검토 시 기준 main | `a3ad340225e53dadd7e2f36ba9ba98e79c06cfd1` |
| OS | macOS 26.6.2 (빌드 25G83), arm64, Apple M4 Pro, 논리 CPU 12개, 메모리 24GiB |
| Python | 3.13.13 (확정). PATH의 기본 `python3`, 실행 직전 `python3 --version`으로 확인, 네 metadata 모두 기록 |
| pilot/main | main. 같은 커밋 pilot은 실행하지 않음(16:58 E2 pilot은 동결 전 코드, 저장소 밖) |

실행한 순서 (prompts/C.md·FREEZE.md 그대로):

1. FREEZE.md의 COMMIT으로 새 clone 또는 worktree 생성, `git status`로 깨끗함 확인. `src/hpsim`, `cases/`, `experiments/`가 동결 커밋과 같은지 `git diff --stat <COMMIT>`로 기록
2. 기존 `hpsim` 프로세스 0개 확인
3. `python3 demo.py`, `python3 -m pytest -q`, `python3 -m hpsim.cli suite cases/extra --out results/week14/macos/regression`
4. E1 → E2 → E3 → E4 순차 실행 (PROTOCOL.md 공통 CLI, `--out results/week14/macos/e1`~`e4`), 각 실행 후 잔류 프로세스 수 기록
5. 각 출력 폴더에 notes.md, 이 문서의 「실제 결과」 채우기

## 사전 기대와 근거

- 실험 조건과 기대값: `docs/SPEC.md` 12절, `docs/week14/PROTOCOL.md`, `experiments/expected/e1.json`, `experiments/expected/e2.json` (A·B 소유, 실행 전 커밋)
- 원논문: F. Araujo, K. W. Hamlen, S. Biedermann, S. Katzenbeisser, "From Patches to Honey-Patches: Lightweight Attacker Misdirection, Deception, and Disinformation," ACM CCS 2014, doi:10.1145/2660267.2660329. 팀이 보유한 PDF 원문(12쪽)에서 AI가 해당 절을 찾아 정리했고, C 담당자가 같은 절을 직접 읽고 판단에 동의했다(「AI 활용과 확인 범위」). 아래 인용은 짧은 발췌이며 절·쪽은 이 PDF 기준이다.

### C18 연결 단위 처리 (`cases/extra/reconnect_escape.json`)

13주차 기록: 포크 뒤 새 연결 B는 target이 처리, 6/6 일치, 분류 PAPER, 근거 "3절" (`results/counterexamples.md`).

원문에서 확인한 사실:

| 위치 | 내용 |
|---|---|
| 3절 Honey-patch (4쪽) | `hp_init`은 "invoked once per HTTP connection, at the start of the session life cycle". 세션 단위가 HTTP 연결이다 |
| 3절 Listing 3 설명 (4쪽) | decoy 안에서는 `hp_fork`가 아무것도 하지 않아 "multiple attacks within a single attacker session"이 같은 미끼에서 이어진다. 연결(세션) 안에서만 미끼가 유지된다 |
| 3절 LXC Pool (4쪽) | 미끼는 (1) 공격자가 세션을 닫거나 (2) keep-alive 시간 초과 (3) 컨테이너 종료 (4) 세션 시간 초과까지만 공격자 세션을 잡고, 그 뒤 반납·재생성된다. 명세 8절 반납 조건 1~4와 같다 |
| 3절 Reverse Proxy (4~5쪽) | 프록시는 페이로드를 조작하지 않고 공격 탐지 규칙도 없으며 "There is also no session caching" |
| 4.2절 (6쪽) | "The reverse proxy always routes legitimate user connections to the target" |

판단:
- 원논문 설계에는 연결을 넘어 공격자를 추적하는 장치(IP·쿠키 기반 고정 라우팅 등)가 없다. 공격 연결이 닫히면 미끼가 반납되고, 같은 공격자의 새 연결은 프록시에게 일반 연결이므로 target으로 간다. 이 구현의 C18 동작은 원논문 설계와 같다.
- 단, 원논문은 "새 연결로 미끼를 벗어나는 것"을 한계로 **명시하지 않는다.** 위 설계 서술에서 도출한 판단이다.
- 분류: **PAPER 유지 (근거: 3절 hp_init·반납 조건·프록시 무상태, 4.2절 라우팅).** 보고서에는 "원논문이 한계로 명시"가 아니라 "원논문 설계가 연결 단위이므로 원래 방어도 막지 못함"으로 써야 한다.
- 관련 원문 보충: 7절 Deception(10쪽)은 미끼의 실시간 동작이 동시 연결이 없어 target과 달라 오래 관찰하면 탐지될 수 있다고 인정하고, 미끼 수명 제한으로 완화한다고 쓴다. 새 연결로 target과 미끼를 번갈아 관찰하는 공격은 이 채널을 강화할 수 있으나 이는 검증하지 않은 추론이다.

### C19 타이밍 차 분류 (`hpsim.cli bench`, 14주차 E3)

13주차 기록: honeypatched ② 중앙값이 unpatched보다 큼, 분류 PAPER, 원논문 해당 절 `[확인 필요]` (`results/counterexamples.md`).

원문에서 확인한 사실:

| 위치 | 내용 |
|---|---|
| 2.2절 요구사항 2 (3쪽) | "Decoy deployment must be fast, to avoid offering overt, reliable timing channels that advertise the honey-patch" |
| 6.2절 (8쪽) | Apache에서 악성 요청 왕복 시간에 redaction 때문에 약 0.25초의 고정 지연. redaction 사용 시 평균 약 0.40초, 미사용 시 0.15초. 단일 노드 VM, 로컬 실행 |
| 6.3절·Fig. 7 (9쪽) | Lighttpd·Nginx는 0.092초(redaction 없음)~0.156초(있음) |
| 7절 Deception (9쪽) | "Response times are one obvious channel of possible discovery". 공격자가 충분한 타이밍 통계를 모으면 지연으로 허니패치를 구별하려 할 수 있다고 인정. 지연의 대부분은 memory redaction 단계라고 씀 |
| 7절 같은 단락 (9쪽) | 완화 논거: 실제 서버의 잡음 지연이 작은 차이를 가린다, 미패치 서버도 악성 입력에 느리게 응답하는 경우가 많아 공격자에게 오탐이 많다 (참고문헌 [49], [25], [58]. 해당 문헌은 읽지 않음) |

판단:
- **"응답 시간 차로 미끼를 탐지할 수 있다"는 원논문이 직접 인정한 한계다.** 2.2절과 7절이 근거다. 따라서 C19의 범주 자체는 PAPER로 둘 수 있으며 `[확인 필요]`는 위 절로 대체할 수 있다.
- **이 구현에서 관찰한 시간 차의 크기와 원인은 원논문 한계가 아니다.** 원논문의 지연은 CRIU 체크포인트와 memory redaction에서 나온다(6.2절). 이 구현의 포크 경로는 `src/hpsim/honeypatch.py`의 `hp_fork`에서 제어 호출 2회(`/fork/acquire`, `/fork/restore`), JSON 스냅샷 생성, target의 204 포크 표식 응답 뒤 프록시의 미끼 재전송 1회로 구성된다(명세 7.4절, 9.1절 3단계). 재전송·제어 호출·로그·복원 각각의 기여는 따로 측정하지 않았으므로 어느 것이 원인인지 단정하지 않는다.
- 7절의 완화 논거(네트워크 잡음, 미패치 서버도 느림)는 이 구현의 측정 조건에 해당하지 않는다. 127.0.0.1 로컬 측정이라 네트워크 잡음이 없고, 이 구현의 unpatched는 공격 입력에서 더 느려지도록 만들어지지 않았다. 그래서 로컬 측정에서는 시간 차가 실제 배포보다 두드러져 보일 수 있다. 이것은 원논문 수치와 직접 비교할 수 없는 이유이기도 하다(명세 12절 "원논문의 수치와 직접 비교하지 않는다").
- 분류 제안: **PAPER (범주: 원논문 2.2절·7절이 인정한 타이밍 탐지 채널) + 구현상 관찰 (크기·원인: 로컬 재전송·제어 호출 경로, 기여 분해 미측정).** 보고서에 "honeypatched가 N배 느린 것이 원논문의 한계"라고 쓰지 않는다. 공격자의 실제 판별 성공률은 측정하지 않았다.
- 13주차 Windows 측정의 두 덩어리 분포(약 1.5ms, 12~17ms)를 Windows 타이머 해상도로 설명한 것은 여전히 확인하지 않은 추정이다. 14주차 macOS E3(동결 커밋)에서도 honeypatched가 unpatched보다 컸다(중앙값 2.057 vs 0.496ms). OS별로 따로 해석한다.

## 실제 결과

모든 명령 종료 코드 0, 측정 전과 각 명령 후 hpsim 프로세스 0개. 네 metadata 모두 `phase: main`, `dirty: false`, `errors: []`, `status: complete`.

| 실험 | 조건 | 시도 | 성공 | 실패 | 대표값 | 증거 경로 |
|---|---|---|---|---|---|---|
| regression | demo / pytest / extra suite | 27 / 114 / 156 | 27 / 114 / 156 | 0 | ALL PASS, 114 passed, ALL PASS(22종) | `results/week14/macos/regression/` |
| E1 | 9개 조건 × 3회 | 27 | 27 | 0 | 요청 54건 기대값 불일치 0. on에서 공격 요청 leaked 0 | `results/week14/macos/e1/` |
| E2 | pool 0/1/2 × 3회 | 9 | 9 | 0 | 미끼/400 = 0/3, 1/2, 2/1, leaked 0 | `results/week14/macos/e2/` |
| E3 | mode 3개, 예열 3 + 30회 | 90 | 90 | 0 | 중앙값 unpatched 0.496 / patched 0.504 / honeypatched 2.057 ms | `results/week14/macos/e3/` |
| E4 | pool=1, 예열 3 + 30회 | 30 | 30 | 0 | 중앙값 51.329 ms (IQR 1.442) | `results/week14/macos/e4/` |

E1 정책별 공격 요청 leaked/redacted (세 반복 동일, 1회 관측값):

| 입력 | on | off | nofreed |
|---|---:|---:|---:|
| attack 요청 2 | 0/4 | 2/0 | 0/3 |
| freed_session 요청 2 | 0/5 | 5/0 | 2/3 |
| leak_freed 요청 1 | 0/4 | 3/0 | 1/3 |

Windows(D, 같은 COMMIT)와 결정적 출력 비교: E1·E2 `summary.csv`가 줄바꿈만 맞추면 완전히 같다. 회귀검증 건수도 같다.

검증: raw.json을 `experiments/expected/e1.json`과 직접 대조(E1), fork_result·status 집계(E2), raw에서 통계 재계산 후 summary.csv와 대조(E3·E4). 결과와 SHA-256은 `results/week14/macos/validation.json`.

### 제출 전 macOS 새 clone 재현 (2026-12-06)

FINAL_REPORT_REQUIREMENTS.md 12쪽의 권장 절차(새 폴더에 clone한 뒤 README대로 실행)를 macOS에서 수행했다. `report/REVIEW.md`의 새 clone 재현은 Windows 한정이었다. 이 실행은 본측정이 아니며 본측정 수치를 대체하지 않는다.

| 항목 | 값 |
|---|---|
| 일시 | 2026-12-06 13:34 KST부터 |
| 실행 커밋 | 최신 main `c3efac04e0a3e6969439dd6528cccdc1eff1d3d6`. GitHub에서 새로 clone했고 실행 전 `git status --short`는 비어 있었다. `git diff --stat 300f0fb c3efac0 -- src hpsim cases experiments tests demo.py`의 차이는 `experiments/README.md` 문서 1개뿐이라 실행 코드·입력·테스트는 동결 커밋과 같다 |
| 환경 | macOS 26.6.2 (25G83), Apple M4 Pro, Python 3.13.13(`python3`)과 3.9.6(`/usr/bin/python3`) |
| 실행 전·각 명령 후 hpsim 프로세스 | 0개 |

| 명령 | Python 3.13.13 | Python 3.9.6 |
|---|---|---|
| `python3 demo.py` | ALL PASS, 종료 코드 0, 약 10초. clone에 커밋된 `results/demo.txt`와 `compare` SAME | 같음 |
| `python3 -m pytest -q -p no:cacheprovider` | 114 passed in 28.16s | 미실행 (시스템 Python에 pytest 미설치) |
| `python3 -m hpsim.cli suite cases/fixed --out <clone 밖>` | ALL PASS, 3종 15/15 | 같음 |
| `python3 -m hpsim.cli suite cases/extra --out <clone 밖>` | ALL PASS, 22종 156/156 | 같음 |
| extra `suite.txt` 비교 | `results/week14/macos/regression/suite.txt`, `results/week14/windows/regression/extra/suite.txt`와 모두 SAME | 같음 |

suite 출력은 clone 밖 임시 경로에 썼다. README 예시의 `--out results/week14/windows/regression/extra`를 새 clone에서 그대로 쓰면 커밋된 Windows 본측정 원자료를 덮어쓰기 때문이다(아래 「누락과 다음 확인」). demo는 README 설명대로 clone의 `results/demo.*`를 덮어썼고, 이 변경은 커밋하지 않았다. 실행 로그는 저장소에 넣지 않았다.

## 결과 해석과 대안 설명

- E3: 이 Mac에서 honeypatched 중앙값이 unpatched보다 약 1.56ms(약 4.1배) 컸고 honeypatched 최솟값 1.870ms가 다른 두 모드의 최댓값(0.648, 0.835ms)보다 크다. C19의 "honeypatched가 느리다"는 관찰이 macOS 본측정에서도 나타났다. 원인 분해는 하지 않았다.
- E3 unpatched와 patched는 중앙값 차 0.008ms로 범위가 겹친다. 이 측정으로 둘 사이 차이를 말하지 않는다.
- Windows E3는 중앙값 13~34ms, 표준편차 8~18ms로 Mac(0.5~2ms, 표준편차 0.05~0.07ms)과 크기·분산이 크게 다르다. 13주차 Windows의 두 덩어리 분포와 함께 Windows 쪽 타이머·스케줄링 영향일 수 있으나 확인하지 않은 추정이다. OS 간 우열은 말하지 않는다.
- E4 51.3ms에는 연결 종료 전달, 자식 프로세스 종료·기동, READY, 10ms 폴링 지연이 섞여 있다.

원논문 검토에서 나온 해석 원칙:
- E3의 honeypatched 지연은 "이 구현의 포크 경로 비용"으로만 쓴다. CRIU·redaction 지연(원논문 0.25초)과 같은 것으로 쓰지 않는다.
- E4는 반납부터 available 관측까지로, 연결 종료 전달·프로세스 종료·기동·READY·폴링 지연이 섞인다(PROTOCOL.md). 원논문의 컨테이너 recycle(destroy, clone, start, 3절)과 같은 지표가 아니다.
- E3·E4 응답 시간은 OS 간 우열을 말하지 않는다. Windows와는 결정적 출력(E1·E2, demo·suite 판정)만 비교한다.

## 반례 분류와 남은 한계

| 번호 | 이전 분류 | 검토 후 | 근거 | 변경 사유 |
|---|---|---|---|---|
| C18 | PAPER (3절) | PAPER 유지 | 원논문 3절 4쪽(hp_init 연결당 1회, 반납 조건, 프록시 무상태), 4.2절 6쪽 | 근거 절을 구체화. 원논문이 명시한 한계가 아니라 설계에서 도출한 판단임을 덧붙임 |
| C19 | PAPER, 원문 `[확인 필요]` | PAPER(범주) + 구현상 관찰(크기·원인) | 원논문 2.2절 3쪽, 6.2절 8쪽, 7절 9쪽 | `[확인 필요]` 해소. 측정한 시간 차의 원인은 원논문과 다른 구현 경로이며 분해 측정이 없어 단정하지 않음 |

`results/counterexamples.md`는 13주차 기록이고 C 소유가 아니라 수정하지 않았다. 위 정정 반영 여부는 D(INDEX)와 사용자가 정한다.

## AI 활용과 확인 범위

- AI 작성: Claude Code (Claude Opus 5.5)가 원논문 PDF 텍스트를 추출해 해당 절을 찾고 이 문서 전체 초안을 작성했다. 작업 지시는 `docs/week14/prompts/C.md`.
- 에이전트 실행: `git fetch`, FREEZE.md 상태 확인, 원논문 PDF 텍스트 추출, `src/hpsim/honeypatch.py`의 `hp_fork` 확인, 로컬 Python 버전 확인. PR #14의 E2·E4 pilot 시험 실행과 pytest(109 passed)는 저장소에 결과를 넣지 않았다. 본측정(2026-12-03 17:59~18:03 KST): GitHub 전체 clone, 동결 커밋 checkout, 회귀검증·E1~E4 명령 실행, 프로세스 수 확인, 결과 독립 검증(validation.json), Windows와 E1·E2 비교, `results/week14/macos/NOTES.md`와 이 문서의 결과 절 작성. 제출 전 재현(2026-12-06): 최신 main 새 clone, README 명령 실행과 compare, 이 문서의 재현 절 작성.
- 사람 직접 확인: 2026-12-03 C 담당자가 원논문의 C18 근거(3절 4~5쪽, 4.2절 6쪽)와 C19 근거(2.2절 3쪽, 6.2절 8쪽, 7절 9~10쪽)를 직접 읽고 위 판단에 동의했다. 이 문서에 인용한 7개 문장(3절 hp_init·반납 조건·no session caching, 4.2절 라우팅, 2.2절 timing channels, 6.2절 0.25초, 7절 Response times)을 원문 쪽수와 하나씩 대조했고 오류는 없었다. 같은 날 C 담당자가 Mac에서 `python3 experiments/e2_pool.py --phase pilot --repeat 1`을 직접 실행해 pool 0/1/2의 decoy·400 건수가 0/3, 1/2, 2/1이고 세 조건 모두 OK임을 확인했다(pilot, 출력은 저장소 밖). 같은 날 18:10 C 담당자가 macOS 본측정의 `results/week14/macos/NOTES.md` 수치를 각 실험의 raw 원자료와 직접 대조했다. 그 외 항목(PR #14의 E4 pilot, 2026-12-06 새 clone 재현 등)은 사람 확인 미기록
- 채택·수정: 13주차 C19의 `[확인 필요]`를 원논문 2.2절·7절로 대체 제안. C18 근거 절을 3절·4.2절로 구체화.

### 작업·검증 타임테이블 (KST)

시각은 git 커밋·PR 기록에서 가져왔다. 사람 직접 확인 시각은 C 담당자가 알려 준 시각이다.

| 시각 | 구분 | 내용 | 근거 |
|---|---|---|---|
| 12-03 16:16 | AI 작성·에이전트 실행 | C18·C19 원논문 검토 초안 커밋, PR #13 생성 | `c232ff2` |
| 12-03 16:28 | AI 작성·에이전트 실행 | B 동의 후 E2·E4 도구 수정, Mac pilot과 pytest 109 passed, PR #14 생성 | `4769b73` |
| 12-03 16:37 | 사람 확인 (진술) | C 담당자가 원논문을 읽고 동의했다고 밝혀 기록 | `8f2961e` |
| 12-03 16:38 | 사람 결정 | C 담당자 요청으로 PR #14, #13 머지 (PR #14는 B 리뷰 전) | `e5fd667`, `230f487` |
| 12-03 16:54 | 사람 직접 확인 | 인용 7개 문장을 원문 쪽수와 대조, 오류 없음 | 이 문서 |
| 12-03 16:58 | 사람 직접 확인 | E2 pilot 직접 실행, 0/3·1/2·2/1 모두 OK | 출력은 저장소 밖 |
| 12-03 17:59~18:03 | 에이전트 실행 | macOS 회귀검증·E1~E4 본측정 (동결 커밋 `300f0fb`, 재실행 없음) | `results/week14/macos/execution/execution.json` |
| 12-03 18:01:22 | 에이전트 실행 오류 | 셸 인용 오류로 E1·E2 명령이 파일을 찾지 못하고 종료(코드 2). 실험 코드 미실행, 출력 없음. 측정 시도 아님 | 같은 파일 |
| 12-03 18:10 | 사람 직접 확인 | 본측정 NOTES.md 수치를 raw 원자료와 대조 | `results/week14/macos/NOTES.md` |
| 12-06 13:34~ | 에이전트 실행 | 최신 main `c3efac0` macOS 새 clone 재현 (demo·pytest·suite, Python 3.13.13·3.9.6), 모두 통과 | 이 문서 「제출 전 macOS 새 clone 재현」, 로그는 저장소 밖 |

## 작성자가 보고서에 쓸 수 있는 문장

- 원논문은 `hp_init`을 HTTP 연결마다 한 번 호출하고 연결이 끝나면 미끼를 반납하므로, 새 연결로 미끼를 벗어나는 C18 상황은 원래 설계도 막지 못한다(Araujo et al. 2014, 3절·4.2절). 단, 원논문이 이를 한계로 명시하지는 않았다.
- 원논문은 응답 시간이 허니패치 탐지 채널이 될 수 있음을 직접 인정했다(2.2절 요구사항 2, 7절 Deception).
- 원논문의 지연(Apache 약 0.25초)은 memory redaction에서 나오며, 이 구현에서 관찰한 지연은 제어 호출과 요청 재전송 경로에서 나오므로 두 수치를 직접 비교하지 않는다(6.2절, 명세 12절).
- 원논문의 완화 논거인 네트워크 잡음은 127.0.0.1 로컬 측정에는 없으므로, 로컬에서 관찰한 시간 차가 실제 배포에서의 탐지 가능성을 그대로 뜻하지 않는다.
- 동결 커밋 300f0fb에서 macOS와 Windows의 E1·E2 결정적 출력(정책별 leaked/redacted, pool별 미끼/400 건수)은 완전히 같았다.
- macOS 로컬 측정에서 honeypatched 공격 요청 응답 중앙값은 2.06ms로 unpatched 0.50ms보다 컸다(각 30회). 이는 이 구현의 포크 경로 비용이며 공격자 판별 성공률은 측정하지 않았다.

## 누락과 다음 확인

- 실행 환경 부하 격리는 하지 않았다(다른 앱 실행 여부 미확인)
- README(D 소유) 확인 사항, 수정하지 않음: 「추가 사례와 반례」·「14주차 구조 전환 안내」의 suite 예시가 `--out results/week14/windows/regression/extra`를 써서 새 clone에서 그대로 실행하면 커밋된 Windows 본측정 원자료를 덮어쓴다. 「확인한 환경」 줄은 12주차 값(macOS Python 3.9.6, 3.15.2)이다
- 원논문 7절이 인용한 참고문헌 [24], [25], [49], [58]은 읽지 않았다. 완화 논거를 보고서에 쓰려면 원문 확인 필요
- C19의 지연 원인 분해(재전송, 제어 호출, 스냅샷, 로그)는 측정 계획에 없다. 원인은 추정으로 남는다
- 사람 검토: 원논문 근거(16:54)와 본측정 NOTES.md 수치의 raw 대조(18:10)는 C 담당자 확인 완료(2026-12-03). 실험 metadata의 `human_review: not_recorded`는 실험기가 실행 시점에 쓴 값이라 원자료를 고치지 않았고, 사람 확인은 이 문서와 NOTES.md에 기록한다

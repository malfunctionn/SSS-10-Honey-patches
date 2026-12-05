# 14주차 A 담당 실험 근거 (E1)

> 이 문서는 최종 보고서 본문이 아니라 A 파트 실험 및 해석의 근거 기록이다. 예비실험과 공식 본측정을 구분한다.

## 맡은 범위와 실제 기여

- 12주차: 모델 메모리(`Record`, `Heap`, `Session`)의 비밀정보 치환, 스냅샷 및 상태 복원 구현·검증. 기존 기록: [`docs/A-part-log.md`](../A-part-log.md).
- 13주차: C01~C04·C21 반례 테스트와 C02 공개 시드의 예측 가능성 검증. 기록: [`results/counterexamples.md`](../../results/counterexamples.md), [`tests/test_cx_memory.py`](../../tests/test_cx_memory.py).
- 14주차 신규 **[AI 작성]**: [`experiments/e1_redaction.py`](../../experiments/e1_redaction.py), [`experiments/expected/e1.json`](../../experiments/expected/e1.json), 이 문서. 다른 팀원 소스·고정 사례는 수정하지 않음.
- A 담당 14주차 커밋: `c4b8b7e` (E1 구현), `8e5a79c` (WSL 예비실험 기록). E1은 PR #12로 main에 반영됐다.

## 실행 기준과 환경

- 설계 근거: [`docs/SPEC.md` 5.3, 10.2, 11.1~11.2, 12절](../SPEC.md), [`docs/week14/PROTOCOL.md`](../week14/PROTOCOL.md).
- 실험 조건: `honeypatched`, `pool=2` 고정; `attack`, `freed_session`, `leak_freed` 각 입력에서 `redact=on/off/nofreed`만 변경. 9조건 × 3회 = **27회**, 예열 없음.
- 실행기는 한 실행마다 **새 프록시**를 생성하며 원본 시나리오 파일의 `expect`는 수정하지 않는다. 각 요청의 `status`, `handled_by`, `leaked`, `redacted`, `forked`를 미리 등록한 기대값과 별도 비교한다.
- 시험 실행 명령: `python3 experiments/e1_redaction.py --repeat 3 --phase pilot --out results/week14/pilot/A/e1/<새-묶음>`.
- 공식 Windows/macOS 실행: **완료**. D의 Windows와 C의 Mac에서 동결 커밋 `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`로 E1을 각 27회 실행해 모두 성공했다. 양 OS 원자료와 확인 주체는 아래 취합 기록을 따른다.
- ZIP 기반 로컬 시험은 `.git`이 들어 있지 않으므로, 별도 임시 저장소로 검증하면 그 커밋은 **팀 GitHub의 기준 커밋이 아니다**. 최종 근거는 실제 팀 Git 체크아웃에서 다시 실행한 `metadata.json`으로 대체한다.

## 사전 기대와 근거

원본 입력 파일: [`cases/fixed/attack.json`](../../cases/fixed/attack.json), [`cases/extra/freed_session.json`](../../cases/extra/freed_session.json), [`cases/extra/leak_freed.json`](../../cases/extra/leak_freed.json).

아래 표는 HTTP 응답에서 **공격 요청**의 예상 결과다. 정상/세션 조회 요청의 사전 기대는 [`expected/e1.json`](../../experiments/expected/e1.json)의 `requests`에 별도로 기록해 둔다.

| 입력 | 정책 | leaked | redacted | HTTP 상태 / 처리 주체 |
|---|---|---:|---:|---|
| attack | on | 0 | 4 | 200 / decoy |
| attack | off | 2 | 0 | 200 / decoy |
| attack | nofreed | 0 | 3 | 200 / decoy |
| freed_session | on | 0 | 5 | 200 / decoy |
| freed_session | off | 5 | 0 | 200 / decoy |
| freed_session | nofreed | 2 | 3 | 200 / decoy |
| leak_freed | on | 0 | 4 | 200 / decoy |
| leak_freed | off | 3 | 0 | 200 / decoy |
| leak_freed | nofreed | 1 | 3 | 200 / decoy |

- `attack`은 64바이트 읽기로 살아 있는 H1·H2를 노출할 수 있지만, 해제된 H3 구간(64~83)은 읽지 않는다. `on`은 스냅샷 전체의 민감 레코드 4건(H1~H4)을 치환하므로 응답 노출 0건, 치환 4건이다. `nofreed`는 H3를 제외하므로 치환 3건이지만 해당 응답의 노출은 여전히 0건이다.
- `freed_session`은 미리 닫은 다른 연결의 토큰과 H3를 포함한 148바이트 읽기다. `on` 5건 치환/노출 0건, `nofreed` 3건 치환/노출 2건, `off` 0건 치환/노출 5건을 예상한다.
- `leak_freed`는 84바이트까지 읽으며, `nofreed`에서 H3(carol) 실제 값 1건이 남는 것을 기대한다. **자기 연결의 세션 토큰은 leaked 계수에서 제외**한다(명세 10.2절).
- `redacted`는 **스냅샷에서 치환한 레코드 수**이지 응답에 나타난 가짜 값의 수가 아니다. 그래서 `attack/on`은 응답에 H1·H2만 보이더라도 `redacted=4`다.

## 실제 결과

- **13주차 근거(별도):** A 전용 단위 테스트 35개 통과 기록은 `docs/A-part-log.md`를 참고한다. 이번 E1 측정 27회와는 별개다.
- **14주차 ZIP 기반 로컬 예비실험 [에이전트 실행]:** Linux/Python 3.13.5 환경에서 9조건 × 3회 = **27회 전부 PASS**, 요청별 관측값 **54건 모두 사전 기대와 일치**, 실패 0건. 출력은 로컬 검증 폴더 `results/week14/pilot/A/e1/local-zip-check3/`의 `raw.json`(54건), `summary.csv`(요청별 18행), `console.txt`, `notes.md`, `metadata.json`으로 생성했다. **로컬에서 ZIP을 임시 Git 저장소로 초기화해 얻은 커밋 `8303bdc2de462bb91cf792af7cddff187c078759`은 팀 GitHub의 커밋이 아니므로, 이 로그를 정식 Windows/macOS 결과나 공식 기준 커밋 증거로 사용하지 않는다.** 이후 실제 팀 Git 체크아웃에서도 WSL 예비실험 27회를 직접 실행해 통과했다.
- **추가 단위 회귀 검증 [에이전트 실행]:** Linux/Python 3.13.5에서 `python3 -m pytest -q -p no:cacheprovider tests/test_memory.py tests/test_cx_memory.py` → **31 passed (0.06s)**. 전체 pytest는 이 환경에서 제한 시간 안에 완료되지 않아 **미확인**이다. `FREEZE.md`가 READY가 아닐 때 main E1 실행이 차단되는 것도 확인했다.
- **Windows·macOS 본측정:** 각 27/27 성공, 요청 관측 54건씩 사전 기대값과 일치했다. 결과는 `results/week14/macos/e1/`, `results/week14/windows/e1/`에 있으며 두 summary.csv는 같다. 2026-12-05 원자료 취합에서 다시 대조했다.

## 결과 해석과 대안 설명

- **사전 해석:** `on`은 해제된 레코드를 포함하여 다른 사용자의 등록된 비밀값을 치환한다. `nofreed`는 해제 레코드를 보호하지 않으므로 `freed_session`과 `leak_freed`에서 노출이 예상된다. `off`는 치환을 하지 않으므로 동일 입력의 노출 수가 가장 크다.
- 이 실험에서 비교하는 것은 모델에 등록된 민감 레코드의 결정적 동작이며, 실제 프로세스 메모리 전체의 비밀 보호 효과나 다른 워크로드의 탐지율이 아니다.
- 결과가 예상과 다르면 `expected/e1.json`이나 고정 입력을 고치지 않고, 원본 요청·관찰·로그·실행 커밋을 확인해 차이 원인을 기록한다.

## 반례 분류와 남은 한계

- **C01, C21: 반례 없음(의도된 설정 차이):** `nofreed`와 `off`의 노출은 해당 설정이 해제 레코드 또는 전체 치환을 제외했기 때문이며, 기본 `on`에서 같은 입력이 보호되는 것과 대조한다.
- **C02: SCOPE:** 가짜 값은 공개된 고정 시드와 레코드 식별자에서 생성되어 사전에 계산할 수 있다. 이는 실험 간 재현성을 위한 이 구현의 선택이며, 실제 공격자의 미끼 판별 성공률은 측정하지 않았다. 해결 방향은 배포별 비공개·예측 불가능한 시드다. 복사·로그에 남은 등록되지 않은 비밀값의 누락도 별도 한계다.
- **원논문과 차이:** 원논문 CCS 2014의 실제 프로세스 체크포인트/복원과 메모리 치환 및 컨테이너 격리 대신, 이 프로젝트는 JSON 모델 힙, 결정적 가짜 값, 로컬 미끼 프로세스를 사용한다. 출처: [논문 원문](https://personal.utdallas.edu/~hamlen/araujo14ccs.pdf), 특히 메모리 치환 관련 §4.1. *원문 해당 절의 직접 대조는 별도 확인 필요*.

## AI 활용과 확인 범위

- **[AI 작성]** ChatGPT에 A 역할 지시문, 강의자료를 제공해 E1 사전 기대값과 실행기, 이 문서의 초안을 작성하도록 요청했다.
- **[에이전트 실행]** `python3 experiments/e1_redaction.py --repeat 3 --phase pilot --out results/week14/pilot/A/e1/local-zip-check3`를 로컬 ZIP 검증용으로 실행하여 27회 모두 성공했다. 임시 Git 커밋 `8303bdc...`의 메타데이터는 공식 본측정 근거로 재사용하지 않는다. 해당 로컬 시험 원자료는 작성 환경의 임시 디렉터리에 남았고 **이 PR에 포함하지 않는다**.
- **[사람 직접 확인]** 2026-12-03 WSL Ubuntu / Python 3.12.3에서 E1 예비실험 27회를 직접 실행하여 모두 통과했다. 근거: `results/week14/pilot/A/e1/wsl-pilot-01/`. 공식 Windows·macOS 본측정은 이후 D/C가 완료했으며 위 사람 직접 확인 기록은 WSL pilot에 한정한다.
- **채택·수정:** 고정 시나리오의 `expect`와 정책을 덮어쓴 관측값이 다른 점을 구분하기 위해, E1 실행기는 고정 기대값의 `pass`가 아니라 별도 사전 기대값 5개 필드를 비교한다.

## 작성자가 보고서에 쓸 수 있는 문장

- E1은 동일한 세 가지 공격 입력에서 `redact` 정책 세 개만 변경하며, 총 9개 조건을 3회씩 검증하도록 설계했다(근거: `experiments/expected/e1.json`, `docs/week14/PROTOCOL.md`).
- 해제 메모리와 닫힌 다른 세션의 토큰을 포함한 `freed_session`에서 사전 기대값은 `on: leaked=0, redacted=5`, `nofreed: leaked=2, redacted=3`이다(근거: `experiments/expected/e1.json`). **이는 실행 전 기대값이다.**
- C02는 공개 시드로 가짜 데이터를 예측할 수 있는 구현상 선택의 한계로 분류했다(근거: `tests/test_cx_memory.py`, `results/counterexamples.md`).

## 누락과 다음 확인

- E1 도구 PR #12, Windows 본측정 PR #16, Mac 본측정 PR #17이 main에 반영됐다. WSL 예비실험과 양 OS 본측정은 서로 다른 기록이다.
- 같은 동결 커밋의 양 OS E1 본측정 완료: 각 27/27, 실패 0건. [양 OS 근거 취합](../../results/week14/cross_os/README.md)에 표와 경로가 있다.
- 사람 직접 검증 기록과 원논문 §4.1 직접 대조 여부 기입.

### WSL 예비실험 검증 (2026-12-03)

- **[AI 작성]** E1 실험 실행기 및 사전 기대값 작성
- **[직접 확인]** WSL Ubuntu, Python 3.12.3 환경에서 예비실험 실행
- 실행 명령: `python experiments/e1_redaction.py --repeat 3 --phase pilot --out results/week14/pilot/A/e1/wsl-pilot-01`
- 실행 결과: 9개 조건 × 3회 = **27/27 OK, COMPLETE**
- 기준 커밋: `c4b8b7e`
- 결과 경로: `results/week14/pilot/A/e1/wsl-pilot-01/`
- 해당 결과는 예비실험이며, Windows·macOS 공식 본측정과 구분함.

## 2026-12-05 본측정 근거 취합

D의 자료 취합에서 양 OS E1 metadata·raw·기대값·CSV를 대조했다. 앞의 기대값 표는 본측정에서도 모두 일치했다. 문서의 측정 상태 갱신이 A의 새 사람 검토를 뜻하지 않는다. AI 실행·사람 확인 범위는 각 OS NOTES와 C.md의 기록을 따른다.

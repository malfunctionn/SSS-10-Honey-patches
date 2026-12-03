# 14주차 본측정 기준

STATUS: READY

COMMIT: 300f0fb2f2049d4fcd64ecdeb57b732cb55171f5

PROTOCOL_COMMIT: 300f0fb2f2049d4fcd64ecdeb57b732cb55171f5

확정일은 2026-12-03이다. A·B·C의 230f487까지 통합한 뒤 D가 동결 선언 로딩 문제를 보완하고 회귀검증한 코드다. 예열·변수·반복·제외 기준은 바꾸지 않았다. 변경과 검증은 results/week14/readiness/20261203/NOTES.md에 있다.

## C와 D의 실행 순서

전체 clone을 받고, origin/main의 이 문서를 읽어 COMMIT을 확인한다. 아래 명령은 Mac 기준이며 Windows에서는 python3 대신 py를 쓴다.

```text
git fetch origin main
git show origin/main:docs/week14/FREEZE.md
git switch --detach 300f0fb2f2049d4fcd64ecdeb57b732cb55171f5
git status --short
python3 --version
python3 demo.py
python3 -m pytest -q -p no:cacheprovider
python3 -m hpsim.cli suite cases/extra --out results/week14/macos/regression
python3 experiments/e1_redaction.py --phase main --repeat 3 --out results/week14/macos/e1
python3 experiments/e2_pool.py --phase main --repeat 3 --out results/week14/macos/e2
python3 experiments/e3_latency.py --phase main --warmup 3 --n 30 --out results/week14/macos/e3
python3 experiments/e4_recycle.py --phase main --warmup 3 --n 30 --out results/week14/macos/e4
```

Windows는 출력의 macos도 windows로 바꾼다. C가 예정한 Python은 3.13.13이며 실행 전에 버전을 확인한다. 명령은 병렬 실행하지 않는다. 기존 출력이 있다면 원자료를 보존하고 새 run 경로를 사용한다.

지정 COMMIT의 로컬 FREEZE.md가 WAITING으로 보이는 것은 정상이다. READY 선언은 코드 이후의 커밋에 있기 때문이다. 실험기는 fetch로 받은 origin/main의 커밋된 선언을 읽으며, 실행 HEAD가 위 COMMIT과 같은지, 프로토콜이 위 해시와 같은지 검사한다. 작업 파일의 FREEZE.md를 복사·수정하거나 dirty 검사 우회를 하지 않는다.

## 결과 업로드

실행은 위 COMMIT에서 하고 metadata에도 그 해시가 기록돼야 한다. 측정 완료 후 최신 main에서 결과용 브랜치를 만들거나 기존 결과 브랜치에 결과·자기 맥락 문서만 옮겨 PR을 낸다. 재실행으로 원자료를 덮어쓰지 않는다. 실행 커밋과 업로드 커밋은 구분한다.

코드·입력·실험기·기대값·프로토콜이 바뀌면 현재 측정 묶음을 보존하고 D가 새 기준을 지정한다. 이 READY는 본측정 시작 허용이며 본측정 완료를 뜻하지 않는다.

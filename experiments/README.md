# 14주차 실험 도구와 공통 API

실제 모듈은 src/hpsim, 고정 입력은 cases/fixed, 추가 입력은 cases/extra다. 루트에서 py 또는 python3로 실행하며 pip 설치는 필요하지 않다. 테스트만 pytest를 사용한다.

## 현재 준비 상태

- D E3와 공통 결과 저장 헬퍼: 준비·pilot 확인 완료
- A E1와 기대값: PR #12로 준비 완료
- B E2·E4: B 도구에 C가 동의를 받고 PR #14로 실제 hpsim 프록시·attack ② 기반 실행 및 main 단계를 보완
- 본측정: 2026-12-03 FREEZE.md READY. 실행 COMMIT `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`, PROTOCOL_COMMIT `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`. 결과는 아직 대기다.

## E3 시험 실행

```text
py experiments/e3_latency.py --phase pilot --warmup 1 --n 2 --out results/week14/pilot/D/new-run
```

기존 출력이 있으면 거부한다. 새 묶음 경로를 쓴다. 시간 본측정은 --warmup 3 --n 30이며 결정적 실험은 --repeat 3이다. 전체 실행 명령과 체크아웃 순서는 docs/week14/FREEZE.md에 있다. 프로토콜은 docs/week14/PROTOCOL.md를 따른다.

## A·B가 사용할 공통 API

각 스크립트 처음에 저장소 루트를 sys.path에 넣는다. 파일을 직접 실행할 때도 같은 import가 동작해야 한다.

```python
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments import _common
from hpsim import runner
```

- prepare(experiment, args): 출력 경로·측정 단계와 동결 상태를 확인하고 (output, metadata)를 반환한다. experiment는 E1/E2/E3/E4다. args에는 out, 선택적 phase와 repeat 또는 n/warmup을 둔다. main일 때 깨끗한 동결 커밋과 전체 도구를 요구한다. E4는 metadata에 poll_interval_seconds=0.01을 추가한다.
- timing_summary(experiment, condition, samples): 예열을 제외하고 실패를 남기는 시간 요약이다. 표준편차는 n-1, 분위수는 프로토콜의 중앙값 분할 방식이다. E1·E2는 같은 CSV 필드에 해당하는 결정적 관측을 요약한다.
- save_report(output, metadata, samples, summary, notes): metadata.json, raw.json, summary.csv, notes.md를 UTF-8·LF로 저장한다. summary는 사전 목록이며 열은 FIELDS 상수다. console.txt는 각 실행기가 실제 출력과 동일하게 저장한다. 표본마다 갱신해 중단·실패도 보관한다.
- sanitize(value): 예외 메시지에 나오는 저장소·사용자 홈 경로를 제거한다.

실행 결과가 불완전하면 metadata.status를 incomplete로 두고 종료 코드 1로 끝낸다. 유효한 표본을 보충해 실패를 숨기지 않는다. E1·E2는 기존 expect를 설정에 맞춰 덮어쓰지 말고 사전 기대값 파일과 별도로 대조한다.

E3의 raw observations에는 세 요청의 판정과 이벤트가 있고 elapsed_ms는 두 번째 요청의 시간이다. 전체 시나리오 판정이 틀리면 해당 표본의 ok는 false, elapsed_ms는 null이며 원래 관측은 보존한다.

_common.py 변경은 D가 담당한다. A·B가 API 확장이 필요하면 요구사항을 PR에 적는다.

## READY 선언을 읽는 위치

코드 COMMIT은 동결 선언보다 앞서므로 그 체크아웃의 로컬 FREEZE.md에는 WAITING이 남을 수 있다. 실험기는 origin/main의 커밋된 READY 선언을 읽고, 실행 HEAD·프로토콜 해시·선언의 후손 관계를 검증한다. 측정 전 git fetch origin main을 하고 지정 COMMIT으로 detached checkout한다. 얕은 clone이나 FREEZE 작업 파일 덮어쓰기로 우회하지 않는다.

metadata의 freeze_manifest_commit은 READY를 읽은 선언 커밋이며 commit은 실제 실행 코드 커밋이다. E1·E2는 실제 프록시·사전 기대값을, E3·E4는 실제 HTTP와 풀 복귀를 측정한다. 예전 direct-pool·synthetic-proxy pilot은 본측정으로 사용하지 않는다.

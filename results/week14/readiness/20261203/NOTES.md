# 2026-12-03 동결 준비 검증

환경: Windows 11 빌드 26200, Python 3.14.3. 실제 실행 코드와 프로토콜은 300f0fb2f2049d4fcd64ecdeb57b732cb55171f5다.

| 검증 | 결과 | 로그 |
|---|---|---|
| py -m pytest -q -p no:cacheprovider | 114 passed in 61.94s | pytest.txt |
| py demo.py | ALL PASS 27/27 | demo-console.txt, demo.txt, demo.json |
| py -m hpsim.cli suite cases/extra --out results/week14/readiness/20261203/extra | ALL PASS 22종 156/156 | extra/suite.txt, extra/suite.json |
| E2 --phase pilot --repeat 3 | 9/9 성공 | e2-pilot/ |
| E4 --phase pilot --warmup 1 --n 2 | 3/3 성공 | e4-pilot/ |
| E1 사전 기대값 로딩 | 9조건 구조·경로 확인 | experiments/expected/e1.json |
| 종료 후 hpsim 프로세스 | 0개 | Get-CimInstance Win32_Process에서 python의 -m hpsim 명령행 조회 |

pytest는 임시 위치의 테스트 패키지를 PYTHONPATH로 사용했다. E2·E4의 실제 명령과 원자료는 각 metadata.json과 raw.json에 있다. pilot이며 본측정 결과로 사용하지 않는다. E1의 이번 본측정은 수행하지 않았고 기존 A pilot과 구분한다.

기존 109개에 새 동결 선언 검증 5개를 추가해 총 114개다. 테스트는 코드 체크아웃보다 나중에 커밋된 READY 사용, 수정된 코드 거부, 다른 실행 해시 거부, 다른 프로토콜 해시 거부, E2 반복 수 검사에 대한 검증을 포함한다.

동결 보완은 origin/main의 커밋된 선언을 읽는 절차와 해시 검증이며 실험 조건·예열·반복·제외 기준을 바꾸지 않았다. E1 notes의 main/pilot 구분만 바로잡았다.

AI가 코드·문서 작성과 명령 실행을 수행했다. 이번 기록에서 사람의 새 수동 검토는 주장하지 않는다. C의 원논문 직접 검토는 C.md의 별도 기록이다.

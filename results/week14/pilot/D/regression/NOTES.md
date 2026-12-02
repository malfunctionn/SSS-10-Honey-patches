# D 구조 전환과 E3 회귀검증

2026-12-02, Windows 11 빌드 26200, Python 3.14.3.

- 구조 전환 d351350의 코드에서 demo 27/27, cases/extra 22개 156/156, 기존 pytest 105개 통과(69.61초).
- E3 준비 a910ff7 코드에서 새 테스트 포함 pytest 109개 통과(74.87초).
- 명령: py demo.py, py -m hpsim.cli suite cases/extra --out <임시 출력>, py -m pytest -q -p no:cacheprovider.
- pytest는 임시 위치에 설치한 패키지를 PYTHONPATH로 지정했다. 런타임 추가 설치는 없다.
- 기존 JSON 25개 SHA-256 일치, 기존 results 기록 변경 없음.
- C20 자식 종료 테스트가 전체 회귀검증에 포함돼 통과했다. 다른 사용자 작업의 Python 프로세스는 종료하지 않았다.
- E3 공식 실행은 FREEZE가 READY가 아니므로 종료 코드 2로 차단됨을 별도 확인했다.
- 이 폴더는 준비 단계 검증이며 E1~E4 본측정이나 Mac 검증을 뜻하지 않는다.
- 에이전트가 명령을 실행했다. 사람의 수동 검토는 미기록이다.

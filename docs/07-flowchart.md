# 서비스 순서도

같은 골든셋을 재생하고 새 실패가 배포 판단에 반영되는 경로

## 평가 흐름

![골든셋에서 기준·후보 평가, 결과 대조, SQLite 저장 후 HOLD 또는 PASS 분기.](assets/replaygate-flow.png)

## 판정 조건

후보 질문이 모두 통과하고 평가 사례가 하나 이상이면 PASS다. 새 회귀나 남아 있는 실패가 있거나 빈 평가이면 HOLD를 반환한다.

## CLI 결과

```text
python replaygate.py --eval
python replaygate.py --show 1
```

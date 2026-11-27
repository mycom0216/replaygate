# 데이터 정의서

SQLite 물리 스키마와 고정 평가 입력을 설명한다.

## evaluation_run

| 컬럼 | 타입 | 제약과 의미 |
| --- | --- | --- |
| id | INTEGER | PK. 실행 번호 |
| created_at | TEXT | 필수. UTC ISO 8601 시각 |
| fixture_sha256 | TEXT | 필수. 입력 바이트 SHA-256 |

## case_result

| 컬럼 | 타입 | 제약과 의미 |
| --- | --- | --- |
| run_id · case_id | INTEGER · TEXT | 복합 PK. run_id는 실행 FK |
| question | TEXT | 필수. 질문 원문 |
| expected_source · required_term | TEXT | NULL 허용. 답변 보류 사례 표시 |
| baseline_source · candidate_source | TEXT | NULL 허용. 양쪽 인용 문서 ID |
| baseline_answer · candidate_answer | TEXT | 필수. 양쪽 실제 출력 |
| baseline_pass · candidate_pass | INTEGER | 필수. 0 또는 1 |

## 스키마 ERD

![evaluation_run 1대 다 case_result. run_id가 실행을 참조한다.](assets/replaygate-erd.png)

## 평가 입력과 보존

fixtures.json의 documents, versions, cases가 원본이다. 실행에는 입력 해시와 질문별 응답을 저장한다. 해시로 원본 일치 여부를 확인하며 원본 파일 자체는 실행 테이블에 보관하지 않는다.

## 조회 예시

```text
SELECT case_id, baseline_source, candidate_source
FROM case_result WHERE run_id = ? AND baseline_pass > candidate_pass;
```

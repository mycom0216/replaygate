-- 실행 헤더 한 행은 데이터 파일의 해시와 시각을 연결한다. 같은 파일에서도 평가를 여러 번 실행할 수 있다.
CREATE TABLE IF NOT EXISTS evaluation_run (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    fixture_sha256 TEXT NOT NULL,
    UNIQUE (id)
);

-- 각 질문의 기준/후보 출처와 답변을 한 행에 남기므로 당시 결과를 별도 검색 없이 비교할 수 있다.
CREATE TABLE IF NOT EXISTS case_result (
    run_id INTEGER NOT NULL REFERENCES evaluation_run(id) ON DELETE CASCADE,
    case_id TEXT NOT NULL,
    question TEXT NOT NULL,
    expected_source TEXT,
    required_term TEXT,
    baseline_source TEXT,
    baseline_answer TEXT NOT NULL,
    baseline_pass INTEGER NOT NULL CHECK (baseline_pass IN (0, 1)),
    candidate_source TEXT,
    candidate_answer TEXT NOT NULL,
    candidate_pass INTEGER NOT NULL CHECK (candidate_pass IN (0, 1)),
    PRIMARY KEY (run_id, case_id)
);

CREATE TABLE IF NOT EXISTS evaluation_run (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    fixture_sha256 TEXT NOT NULL,
    UNIQUE (id)
);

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

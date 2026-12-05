"""골든셋, 배포 판단 및 SQLite 기록의 회귀 테스트."""
from pathlib import Path
import sqlite3
import tempfile
import unittest

from replaygate import answer, evaluate, load_fixture, load_run, save_run, summarize, transition


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.fixture, self.sha = load_fixture()
        self.rows = evaluate(self.fixture)

    # 전체 정답 수가 같아도 이전에 통과한 사례를 놓칠 수 있다. 배포 기준은 합계와 사례별 퇴행을 따로 본다.
    def test_total_score_can_hide_regression(self):
        self.assertEqual(summarize(self.rows), dict(total=6, baseline=5, candidate=5,
                         regressions=1, improvements=1, gate="HOLD"))
        changes = {row["case_id"]: transition(row) for row in self.rows}
        self.assertEqual((changes["Q03"], changes["Q04"]), ("개선", "회귀"))

    def test_abstains_when_no_evidence_or_tie(self):
        for question in ("도시락", "예약 장비"):
            self.assertIsNone(answer(self.fixture, question, "baseline")["source"])

    def test_correct_citation_contains_evidence(self):
        response = answer(self.fixture, "입장 코드", "baseline")
        self.assertEqual(response["source"], "P-ACCESS")
        self.assertIn("30분", response["answer"])

    def test_gate_can_pass(self):
        row = {"baseline_pass": False, "candidate_pass": True}
        self.assertEqual(summarize([row])["gate"], "PASS")
        self.assertEqual(summarize([])["gate"], "HOLD")

    def test_saved_results_and_rollback(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.sqlite3"
            run = save_run(path, self.sha, self.rows)
            self.assertEqual(summarize(load_run(path, run)), summarize(self.rows))
            with self.assertRaises(sqlite3.IntegrityError):
                save_run(path, self.sha, [self.rows[0], self.rows[0]])
            with self.assertRaises(LookupError):
                load_run(path, run + 1)

"""가상 상담 챗봇의 두 검색 버전을 같은 골든셋으로 재생한다."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

ROOT = Path(__file__).resolve().parent
DEFAULT_DB = ROOT / "replaygate.sqlite3"
ABSTENTION = "일치하는 근거를 하나로 좁히지 못했습니다."

def load_fixture(path=ROOT / "fixtures.json"):
    """디스크의 동일한 바이트로 평가 설정과 재현용 해시를 계산한다."""
    payload = path.read_bytes()
    return json.loads(payload), hashlib.sha256(payload).hexdigest()

def tokenize(text):
    # 한글 조합 형태와 영문 대소문자를 맞춘다. 동일 단어의 반복은 점수에 영향을 주지 않는다.
    return set(re.findall(r"[a-z0-9가-힣]+", unicodedata.normalize("NFC", text.casefold())))

def answer(fixture, question, version):
    """검색 점수가 양수인 단독 1위의 근거 원문을 출처 ID와 함께 반환한다."""
    original = tokenize(question)
    aliases = fixture["versions"][version]
    # 질의에 실제로 등장한 단어만 한 번 확장한다. 확장된 단어를 연쇄적으로 확장하지 않는다.
    expanded = original | {alias for token in original for alias in aliases.get(token, ())}
    scored = [(len(expanded.intersection(doc["keywords"])), doc) for doc in fixture["documents"]]
    best_score = max((score for score, _ in scored), default=0)
    winners = [doc for score, doc in scored if score == best_score]
    # 증거가 없거나 서로 다른 문서가 같은 최고 점수를 얻으면 임의로 하나를 선택하지 않는다.
    if best_score == 0 or len(winners) != 1:
        return {"source": None, "answer": ABSTENTION}
    winner = winners[0]
    return {"source": winner["id"], "answer": winner["text"]}

def passes(expected, required_term, response):
    # 답변 보류가 정답인 사례와 특정 출처 및 문구가 정답인 사례를 구분한다.
    if expected is None:
        return response["source"] is None and response["answer"] == ABSTENTION
    return response["source"] == expected and required_term in response["answer"]

def evaluate(fixture):
    rows = []
    for case in fixture["cases"]:
        row = {"case_id": case["id"], "question": case["question"],
               "expected_source": case["expected"], "required_term": case["term"]}
        # 질문과 정답은 고정하고 검색 설정만 바꿔 버전 간 차이를 측정한다.
        for version in ("baseline", "candidate"):
            response = answer(fixture, case["question"], version)
            row[version + "_source"] = response["source"]
            row[version + "_answer"] = response["answer"]
            row[version + "_pass"] = passes(case["expected"], case["term"], response)
        rows.append(row)
    return rows

# 기준 버전과 후보 버전의 통과 여부를 두 비트처럼 비교한다. ‘후보 실패’도 이전에 이미 실패하던 경우와 새로 발생한 회귀를 구분한다.
def transition(row):
    old, new = row["baseline_pass"], row["candidate_pass"]
    if old and not new:
        return "회귀"
    if new and not old:
        return "개선"
    return "통과 유지" if new else "실패 유지"

def summarize(rows):
    # 전체 통과율이 같아도 개별 사례가 새로 실패하면 배포 보류로 처리한다.
    regressions = sum(transition(row) == "회귀" for row in rows)
    improvements = sum(transition(row) == "개선" for row in rows)
    baseline = sum(row["baseline_pass"] for row in rows)
    candidate = sum(row["candidate_pass"] for row in rows)
    return {"total": len(rows), "baseline": baseline, "candidate": candidate,
            "regressions": regressions, "improvements": improvements,
            "gate": "HOLD" if not rows or regressions or candidate != len(rows) else "PASS"}

def connect(db_path):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    return connection

def save_run(db_path, fixture_sha, rows):
    # 실행 헤더와 결과가 항상 함께 남도록 한 트랜잭션으로 기록한다.
    with closing(connect(db_path)) as conn, conn:
        cursor = conn.execute("INSERT INTO evaluation_run(created_at, fixture_sha256) VALUES (?, ?)",
                              (datetime.now(timezone.utc).isoformat(timespec="seconds"), fixture_sha))
        run_id = cursor.lastrowid
        conn.executemany(
            """INSERT INTO case_result VALUES (:run_id, :case_id, :question, :expected_source,
               :required_term, :baseline_source, :baseline_answer, :baseline_pass,
               :candidate_source, :candidate_answer, :candidate_pass)""",
            (dict(row, run_id=run_id) for row in rows),
        )
    return run_id

# 평가 결과는 현재 fixture로 다시 계산하지 않는다. 저장 당시의 답변과 판정이 그대로 나와야 서로 다른 실행을 비교할 수 있다.
def load_run(db_path, run_id):
    with closing(connect(db_path)) as conn:
        exists = conn.execute("SELECT 1 FROM evaluation_run WHERE id = ?", (run_id,)).fetchone()
        if not exists:
            raise LookupError(f"실행 #{run_id}을 찾을 수 없습니다.")
        rows = conn.execute("SELECT * FROM case_result WHERE run_id = ? ORDER BY case_id", (run_id,))
        return [dict(row) for row in rows]

def main():
    cli = argparse.ArgumentParser(description="ReplayGate release regression evaluator")
    cli.add_argument("--db", type=Path, default=DEFAULT_DB)
    cli.add_argument("--version", choices=("baseline", "candidate"), default="candidate")
    # 답변 조회·평가 실행·저장 결과 조회의 부수 효과가 다르므로 한 번에 하나만 허용한다. 옵션이 없으면 CLI 출력 대신 데스크톱 UI를 시작한다.
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--eval", action="store_true")
    mode.add_argument("--show", type=int)
    mode.add_argument("--ask")
    args = cli.parse_args()
    if not (args.eval or args.show is not None or args.ask is not None):
        from desktop import launch
        launch(args.db)
        return 0
    if args.show is not None:
        try:
            rows = load_run(args.db, args.show)
        except LookupError as error:
            cli.error(str(error))
        run_id = args.show
    else:
        fixture, sha = load_fixture()
        if args.ask is not None:
            print(json.dumps(answer(fixture, args.ask, args.version), ensure_ascii=False))
            return 0
        rows = evaluate(fixture)
        run_id = save_run(args.db, sha, rows)
    summary = summarize(rows)
    print(json.dumps({"run_id": run_id, **summary, "cases": rows}, ensure_ascii=False, indent=2))
    # 평가에서 보류는 자동 배포 단계에서도 인식할 수 있도록 종료 코드 1로 반환한다.
    return int(summary["gate"] == "HOLD")

if __name__ == "__main__":
    raise SystemExit(main())

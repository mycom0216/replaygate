"""평가를 실행하고 사례별 근거와 이전 실행을 조회하는 데스크톱 화면."""
import tkinter as tk
from tkinter import ttk

from replaygate import answer, evaluate, load_fixture, load_run, save_run, summarize, transition

def launch(db_path):
    app = tk.Tk()
    app.title("ReplayGate | 챗봇 배포 전 회귀 평가")
    app.geometry("1050x760")
    app.configure(bg="#111b2c")
    style = ttk.Style(app)
    style.theme_use("clam")
    style.configure("Treeview", rowheight=29, font=("Malgun Gothic", 10))
    style.configure("TButton", padding=7, font=("Malgun Gothic", 10))

    shell = tk.Frame(app, padx=24, pady=18, bg="#111b2c")
    shell.pack(fill="both", expand=True)
    def caption(value, size=11):
        return tk.Label(shell, text=value, bg="#111b2c", fg="#e4f2fa",
                        font=("Malgun Gothic", size, "bold"))
    caption("ReplayGate", 27).pack(anchor="w")
    caption("골든셋 기반 챗봇 배포 전 비교 평가").pack(anchor="w", pady=(0, 10))
    navigation = ttk.Frame(shell)
    navigation.pack(fill="x")
    status = caption("골든셋을 실행하거나 저장된 실행 번호를 입력하세요.")
    status.pack(anchor="w", pady=10)
    run_number = ttk.Entry(navigation, width=10)
    tree = ttk.Treeview(shell, columns=("case", "question", "old", "new", "change"), show="headings", height=6)
    for name, label, width in (("case","ID",60),("question","질문",350),("old","기준",95),
                               ("new","후보",95),("change","변경",120)):
        tree.heading(name, text=label)
        tree.column(name, width=width, stretch=name == "question")
    tree.tag_configure("회귀", foreground="#a32036")
    tree.tag_configure("개선", foreground="#06745a")
    tree.pack(fill="x")
    query_bar = ttk.Frame(shell)
    query_bar.pack(fill="x", pady=10)
    question = ttk.Entry(query_bar)
    question.pack(side="left", fill="x", expand=True, padx=(6,8))
    ttk.Label(query_bar, text="질문").pack(side="left", before=question)
    version = ttk.Combobox(query_bar, values=("baseline", "candidate"), state="readonly", width=12)
    version.set("candidate")
    version.pack(side="left", padx=(0,8))
    detail = tk.Text(shell, bg="#1a2b43", fg="#e4f2fa", relief="flat", height=10,
                     padx=12, pady=10, font=("Malgun Gothic", 11), wrap="word", state="disabled")
    detail.pack(fill="both", expand=True)
    displayed = {}

    def show(text):
        detail.configure(state="normal")
        detail.delete("1.0", "end")
        detail.insert("1.0", text)
        detail.configure(state="disabled")

    # 리플레이 실행 결과를 화면 행으로 옮기는 함수입니다. 표시가 바뀐다고 원본 실행 데이터가 다시 계산되는 것은 아닙니다.
    # 화면에서 이전 결과를 열 때는 선택한 실행 ID와 그 실행의 결과 행이 같은 기록을 가리키는지 확인하세요.
    def render(rows, run_id):
        # 표를 다시 그릴 때 행 ID와 결과 객체의 대응도 함께 갱신한다. 이전 실행에서 선택한 행의 답변이 현재 실행의 상세창에 나타나지 않게 한다.
        displayed.clear()
        tree.delete(*tree.get_children())
        for row in rows:
            change = transition(row)
            key = tree.insert("", "end", values=(row["case_id"], row["question"],
                              "PASS" if row["baseline_pass"] else "FAIL",
                              "PASS" if row["candidate_pass"] else "FAIL", change), tags=(change,))
            displayed[key] = row
        stats = summarize(rows)
        status.configure(text=f"실행 #{run_id} · 기준 {stats['baseline']}/{stats['total']} · "
                              f"후보 {stats['candidate']}/{stats['total']} · 개선 {stats['improvements']} · "
                              f"회귀 {stats['regressions']} · {stats['gate']}")
        show("항목을 선택하면 실제 답변, 인용 문서, 기대 조건을 볼 수 있습니다.")

    def run():
        try:
            fixture, sha = load_fixture()
            rows = evaluate(fixture)
            # DB 저장까지 성공한 결과만 화면에 표시한다. 실행 번호로 결과를 다시 열 수 있다.
            run_id = save_run(db_path, sha, rows)
        except Exception as error:
            show(f"평가를 저장하지 못했습니다.\n{error}")
            return
        render(rows, run_id)

    def open_run():
        try:
            run_id = int(run_number.get())
            rows = load_run(db_path, run_id)
        except (ValueError, LookupError) as error:
            show(f"실행 번호를 확인하세요.\n{error}")
            return
        render(rows, run_id)

    def select(_event):
        selected = tree.selection()
        row = displayed.get(selected[0]) if selected else None
        if row:
            show(f"{row['case_id']} · {row['question']}\n"
                 f"기대 출처 {row['expected_source'] or '답변 보류'} · 문구 {row['required_term'] or '해당 없음'}\n\n"
                 f"기준 [{row['baseline_source'] or '보류'}] {row['baseline_answer']}\n"
                 f"후보 [{row['candidate_source'] or '보류'}] {row['candidate_answer']}")

    # 개별 질문은 선택한 버전의 검색 결과만 보여 준다. 골든셋 전체 평가를 저장하는 run과 달리 새로운 실행 기록은 만들지 않는다.
    def ask(_event=None):
        fixture, _ = load_fixture()
        response = answer(fixture, question.get(), version.get())
        show(f"{version.get()} · {response['source'] or '답변 보류'}\n\n{response['answer']}")

    ttk.Button(navigation, text="골든셋 평가 실행", command=run).pack(side="left", padx=(0,12))
    run_number.pack(side="left", padx=(0,8))
    ttk.Button(navigation, text="저장된 실행 열기", command=open_run).pack(side="left")
    ttk.Button(query_bar, text="질문 재생", command=ask).pack(side="left")
    tree.bind("<<TreeviewSelect>>", select)
    question.bind("<Return>", ask)
    app.mainloop()

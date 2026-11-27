"""Windows에서 기본 버튼을 실제 Tk 위젯으로 실행한다."""
from pathlib import Path
import sys
import tempfile
import tkinter as tk
from tkinter import ttk
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop import launch

def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)

def check(app):
    try:
        app.update()
        widgets = list(descendants(app))
        by_text = {item["text"]:item for item in widgets if isinstance(item, ttk.Button)}
        tree = next(item for item in widgets if isinstance(item, ttk.Treeview))
        detail = next(item for item in widgets if isinstance(item, tk.Text))
        run_id, question = [item for item in widgets if type(item) is ttk.Entry]
        by_text["골든셋 평가 실행"].invoke()
        assert len(tree.get_children()) == 6
        tree.selection_set(tree.get_children()[3])
        app.update()
        assert "P-ACCESS" in detail.get("1.0", "end")
        assert "P-BOOK" in detail.get("1.0", "end")
        run_id.insert(0, "1")
        by_text["저장된 실행 열기"].invoke()
        assert len(tree.get_children()) == 6
        question.insert(0, "마이크 빌리기")
        by_text["질문 재생"].invoke()
        assert "P-GEAR" in detail.get("1.0", "end")
        print("GUI smoke passed")
    finally:
        app.destroy()

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        tk.Tk.mainloop = check
        launch(Path(directory) / "gui.sqlite3")

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from kanji_pdf import KanjiPracticePDF, PracticeConfig
from reportlab.lib.units import mm
from PIL import Image, ImageTk
import json, os
import pypdfium2 as pdfium
import pathlib

class KanjiApp:
    def __init__(self, root, config='config.ini'):
        self.root = root
        self.root.title("漢字練習プリントメーカー")
        self.cfg = PracticeConfig(config)
        self.sentences = []

        self.setup_ui()
        self.load_config()

    # ======== UI構築 ========
    def setup_ui(self):
        frame_top = tk.Frame(self.root)
        frame_top.pack(fill="x", pady=5)

        tk.Label(frame_top, text="センテンス").pack()
        self.text = tk.Text(self.root, width=60, height=15)
        self.text.pack(padx=5, pady=5)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill="x", pady=5)

        tk.Button(btn_frame, text="📂 読み込み", command=self.load_sentences).pack(side="left", padx=3)
        tk.Button(btn_frame, text="💾 保存", command=self.save_sentences).pack(side="left", padx=3)
        tk.Button(btn_frame, text="⚙️ 設定編集", command=self.open_config_editor).pack(side="left", padx=3)

        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill="x", pady=5)

        tk.Button(bottom_frame, text="📘 PDF生成", command=self.generate_pdf).pack(side="left", padx=3)
        tk.Button(bottom_frame, text="👀 プレビュー", command=self.preview_pdf).pack(side="left", padx=3)

    # ======== ファイル操作 ========
    def load_sentences(self):
        os.makedirs(r'./texts', exist_ok=True)
        file = filedialog.askopenfilename(
            initialdir=r'./texts',
            filetypes=[("Text Files", "*.txt")])
        if file:
            with open(file, "r", encoding="utf-8") as f:
                self.text.delete("1.0", tk.END)
                self.text.insert(tk.END, f.read())

    def save_sentences(self):
        os.makedirs(r'./texts', exist_ok=True)
        file = filedialog.asksaveasfilename(
            initialdir=r'./texts',
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")])
        if file:
            with open(file, "w", encoding="utf-8") as f:
                f.write(self.text.get("1.0", tk.END))
            messagebox.showinfo("保存", "センテンスを保存しました")

    # ======== PDF生成 ========
    def generate_pdf(self):
        sentences = [s.strip() for s in self.text.get("1.0", tk.END).splitlines() if s.strip()]
        pdf = KanjiPracticePDF(self.cfg)

        # 初期ディレクトリを Documents に設定
        home = pathlib.Path.home()
        if os.name == "nt":
            initial_dir = home / "Documents"
        else:
            initial_dir = home / "Documents"

        file = filedialog.asksaveasfilename(
            initialdir=initial_dir,
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="保存先を選択"
        )
        if not file:
            return

        pdf.save(sentences, output_file=file)
        messagebox.showinfo("完了", f"PDFを生成しました: {file}")

    # ======== PDFプレビュー ========
    def preview_pdf(self):

        sentences = [s.strip() for s in self.text.get("1.0", tk.END).splitlines() if s.strip()]
        pdf = KanjiPracticePDF(self.cfg)
        pdf_bytes = pdf.generate_bytes(sentences)

        # メモリ上のPDFを PyPDFium2 で読み込み
        pdf_mem = pdfium.PdfDocument(pdf_bytes.getvalue())
        images = []

        for i in range(len(pdf_mem)):
            page = pdf_mem[i]
            pil_image = page.render(scale=2).to_pil()  # 解像度調整
            images.append(pil_image)
            page.close()

        pdf_mem.close()

        # プレビューダイアログ
        win = tk.Toplevel(self.root)
        win.title("PDFプレビュー")

        canvas = tk.Canvas(win, width=600, height=500)
        scrollbar = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        frame = tk.Frame(canvas)
        canvas.create_window((0, 0), window=frame, anchor="nw")

        for idx, img in enumerate(images):
            img.thumbnail((580, 820))
            tk_img = ImageTk.PhotoImage(img)
            lbl = tk.Label(frame, image=tk_img, text=f"Page {idx+1}", compound="top")
            lbl.image = tk_img
            lbl.pack(pady=10)

        frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))


    # ======== 設定ファイル操作 ========
    def load_config(self):
        if os.path.exists("config.ini"):
            return  # PracticeConfigが自動で読み込み済み
        else:
            messagebox.showwarning("警告", "config.ini が見つかりません。デフォルト設定を使用します。")

    def save_config(self):
        """設定を config.ini に保存"""
        from configparser import ConfigParser
        config = ConfigParser()

        config["MARGIN"] = {
            "margin_x": self.cfg.margin_x / mm,  # mm換算
            "margin_top": self.cfg.margin_top / mm,
            "margin_bottom": self.cfg.margin_bottom / mm,
            "margin_middle": self.cfg.margin_middle / mm,
            "column_spacing": self.cfg.column_spacing / mm,
        }
        config["FONT_SIZE"] = {
            "box_size": self.cfg.box_size,
            "font_main_size": self.cfg.font_main_size,
            "font_ruby_size": self.cfg.font_ruby_size,
            "font_header_size": self.cfg.font_header_size,
            "font_footer_size": self.cfg.font_footer_size,
        }
        config["TEXT"] = {
            "header_text": self.cfg.header_text,
        }
        config["FILE"] = {"output_file_name": self.cfg.output_file_name}

        with open("config.ini", "w", encoding="utf-8") as f:
            config.write(f)

    # ======== 設定編集ダイアログ ========
    def open_config_editor(self):
        win = tk.Toplevel(self.root)
        win.title("設定編集")
        win.geometry("400x500")

        notebook = ttk.Notebook(win)
        notebook.pack(fill="both", expand=True, padx=5, pady=5)

        sections = {
            "MARGIN": [("margin_x", f"{self.cfg.margin_x / mm:.3}"),
                       ("margin_top", f"{self.cfg.margin_top / mm:.3}"),
                       ("margin_bottom", f"{self.cfg.margin_bottom / mm:.3}"),
                       ("margin_middle", f"{self.cfg.margin_middle / mm:.3}"),
                       ("column_spacing", f"{self.cfg.column_spacing / mm:.3}")],
            "FONT_SIZE": [("box_size", self.cfg.box_size),
                          ("font_main_size", self.cfg.font_main_size),
                          ("font_ruby_size", self.cfg.font_ruby_size),
                          ("font_header_size", self.cfg.font_header_size),
                          ("font_footer_size", self.cfg.font_footer_size)],
            "TEXT": [("header_text", self.cfg.header_text)],
        }

        self.entries = {}
        for sec, pairs in sections.items():
            frame = tk.Frame(notebook)
            notebook.add(frame, text=sec)
            for key, val in pairs:
                tk.Label(frame, text=key).pack(anchor="w", padx=5)
                e = tk.Entry(frame)
                e.insert(0, str(val))
                e.pack(fill="x", padx=10, pady=2)
                self.entries[key] = e

        tk.Button(win, text="💾 設定保存", command=lambda: self.apply_config(win)).pack(pady=5)

    def apply_config(self, win):
        for key, e in self.entries.items():
            val = e.get()
            try:
                if key in ["header_text"]:
                    setattr(self.cfg, key, val)
                else:
                    num = float(val)
                    if "margin" in key or "column_spacing" in key:
                        setattr(self.cfg, key, num * 2.8346)
                    else:
                        setattr(self.cfg, key, num)
            except ValueError:
                messagebox.showerror("エラー", f"{key} の値が不正です。")
                return

        self.save_config()
        messagebox.showinfo("保存", "設定を保存しました。")
        win.destroy()

# ======== 実行部 ========
if __name__ == "__main__":
    root = tk.Tk()
    app = KanjiApp(root, config='config.ini')
    root.protocol("WM_DELETE_WINDOW", lambda: (app.save_config(), root.destroy()))
    root.mainloop()

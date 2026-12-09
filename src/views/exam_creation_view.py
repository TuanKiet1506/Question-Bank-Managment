# -*- coding: utf-8 -*-
"""Form tạo đề của Trương Hoài Bảo, ghép vào ngân hàng câu hỏi hiện tại."""

import tkinter as tk
import random
from tkinter import messagebox, ttk

from src.services.exam_generator import CAC_MUC_DO, ExamGenerator


TEN_MUC_DO = {
    "De": "Dễ",
    "TrungBinh": "Trung bình",
    "Kho": "Khó",
}


class ExamCreationView(ttk.Frame):
    def __init__(self, parent, bank, on_exam_created):
        super().__init__(parent, padding=16)
        self.bank = bank
        self.on_exam_created = on_exam_created
        self.subjects = list(bank.subjects)
        self.subject_by_label = {
            f"{subject.ten_mon} ({subject.id})": subject
            for subject in self.subjects
        }
        self.topic_rows = {}

        ttk.Label(
            self, text="Tạo đề kiểm tra", font=("TkDefaultFont", 16, "bold")
        ).pack(anchor="w", pady=(0, 12))

        fields = ttk.Frame(self)
        fields.pack(fill="x")
        ttk.Label(fields, text="Tên đề").grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar()
        ttk.Entry(fields, textvariable=self.name_var, width=44).grid(
            row=0, column=1, sticky="ew", padx=(8, 24), pady=4
        )
        ttk.Label(fields, text="Seed").grid(row=0, column=2, sticky="w")
        self.seed_var = tk.StringVar(value="1")
        ttk.Entry(fields, textvariable=self.seed_var, width=12).grid(
            row=0, column=3, sticky="w", padx=8, pady=4
        )

        ttk.Label(fields, text="Môn học").grid(row=1, column=0, sticky="w")
        self.subject_var = tk.StringVar()
        self.subject_combo = ttk.Combobox(
            fields,
            textvariable=self.subject_var,
            values=list(self.subject_by_label),
            state="readonly",
            width=42,
        )
        self.subject_combo.grid(
            row=1, column=1, columnspan=3, sticky="w", padx=8, pady=4
        )
        self.subject_combo.bind("<<ComboboxSelected>>", self._on_subject_changed)
        fields.columnconfigure(1, weight=1)

        self.matrix_frame = ttk.LabelFrame(
            self, text="Chọn chủ đề và số câu theo mức độ", padding=8
        )
        self.matrix_frame.pack(fill="both", expand=True, pady=12)

        headings = ttk.Frame(self.matrix_frame)
        headings.pack(fill="x", pady=(0, 6))
        ttk.Label(headings, text="Chủ đề", width=42).pack(side="left")
        for muc_do in CAC_MUC_DO:
            ttk.Label(
                headings, text=TEN_MUC_DO[muc_do], width=15, anchor="center"
            ).pack(side="left")

        self.topic_rows_frame = ttk.Frame(self.matrix_frame)
        self.topic_rows_frame.pack(fill="both", expand=True)
        self.status_var = tk.StringVar()
        ttk.Label(self.matrix_frame, textvariable=self.status_var).pack(
            anchor="w", pady=(6, 0)
        )

        actions = ttk.Frame(self)
        actions.pack(fill="x")
        ttk.Button(
            actions, text="Tạo đề", command=self._tao_de
        ).pack(side="right")

        if self.subjects:
            self.subject_combo.current(0)
            self._dung_danh_sach_chu_de()
        else:
            self.subject_combo.configure(state="disabled")
            self.status_var.set("Ngân hàng chưa có môn học để tạo đề.")

    def _on_subject_changed(self, _event=None):
        self._dung_danh_sach_chu_de()

    def cap_nhat_ngan_hang(self, bank):
        """Đọc lại môn và chủ đề sau khi người dùng mở ngân hàng khác."""
        self.bank = bank
        self.subjects = list(bank.subjects)
        self.subject_by_label = {
            f"{subject.ten_mon} ({subject.id})": subject
            for subject in self.subjects
        }
        self.subject_combo["values"] = list(self.subject_by_label)
        if self.subjects:
            self.subject_combo.configure(state="readonly")
            self.subject_combo.current(0)
        else:
            self.subject_var.set("")
            self.subject_combo.configure(state="disabled")
        self._dung_danh_sach_chu_de()

    def _dung_danh_sach_chu_de(self):
        for child in self.topic_rows_frame.winfo_children():
            child.destroy()
        self.topic_rows.clear()

        subject = self.subject_by_label.get(self.subject_var.get())
        if subject is None:
            self.status_var.set("Chọn môn học để xem các chủ đề.")
            return
        if not subject.chu_de:
            self.status_var.set("Môn học này chưa có chủ đề.")
            return

        self.status_var.set("")
        for topic in subject.chu_de:
            row = ttk.Frame(self.topic_rows_frame)
            row.pack(fill="x", pady=2)
            selected = tk.BooleanVar(value=False)
            ttk.Checkbutton(
                row, text=f"{topic.ten_chu_de} ({topic.id})", variable=selected
            ).pack(side="left", fill="x", expand=True)
            counts = {}
            for muc_do in CAC_MUC_DO:
                count = tk.StringVar(value="0")
                tk.Spinbox(
                    row,
                    from_=0,
                    to=999,
                    width=8,
                    textvariable=count,
                    justify="center",
                ).pack(side="left", padx=(0, 18))
                counts[muc_do] = count
            self.topic_rows[topic.id] = {
                "selected": selected,
                "counts": counts,
            }

    def _tao_de(self):
        ten_de = self.name_var.get().strip()
        if not ten_de:
            messagebox.showerror("Thiếu thông tin", "Vui lòng nhập tên đề.")
            return
        try:
            seed = int(self.seed_var.get().strip())
            subject = self.subject_by_label[self.subject_var.get()]
            matrix = []
            for topic_id, row in self.topic_rows.items():
                if not row["selected"].get():
                    continue
                for muc_do in CAC_MUC_DO:
                    so_cau = int(row["counts"][muc_do].get())
                    if so_cau < 0:
                        raise ValueError("Số câu không được âm.")
                    if so_cau > 0:
                        matrix.append({
                            "topic_id": topic_id,
                            "muc_do": muc_do,
                            "so_cau": so_cau,
                        })
            if not matrix:
                raise ValueError("Hãy chọn chủ đề và nhập ít nhất một câu.")
            while True:
                ma_de = "E" + str(random.randint(1, 999999))
                if not any(de.id == ma_de for de in self.bank.exams):
                    break
            exam = ExamGenerator(self.bank).sinh_de(
                matrix, seed=seed, ten_de=ten_de, ma_de=ma_de)
        except (KeyError, TypeError, ValueError) as exc:
            messagebox.showerror("Không thể tạo đề", str(exc))
            return

        self.on_exam_created(exam)

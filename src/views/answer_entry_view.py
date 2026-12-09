# -*- coding: utf-8 -*-
"""Form nhập câu trả lời của Trương Hoài Bảo, dùng tài khoản sinh viên đăng nhập."""

import tkinter as tk
from tkinter import ttk


class AnswerEntryView(ttk.Frame):
    def __init__(self, parent, exam, thi_sinh, on_submit, on_back):
        super().__init__(parent, padding=12)
        self.exam = exam
        self.on_submit = on_submit
        self.answer_vars = {}

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 8))
        ttk.Button(header, text="Quay lại đề", command=on_back).pack(side="left")
        ttk.Label(
            header,
            text=f"Nhập bài làm — {exam.ten_de}",
            font=("TkDefaultFont", 14, "bold"),
        ).pack(side="left", padx=12)

        ttk.Label(self, text="Thí sinh: " + thi_sinh).pack(anchor="w", pady=(0, 8))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)
        canvas = tk.Canvas(body, highlightthickness=0)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
        self.questions_frame = ttk.Frame(canvas, padding=(0, 0, 8, 0))
        self.questions_window = canvas.create_window(
            (0, 0), window=self.questions_frame, anchor="nw"
        )
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.questions_frame.bind(
            "<Configure>",
            lambda _event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                self.questions_window, width=event.width
            ),
        )

        for index, cau in enumerate(exam.cac_cau, start=1):
            self._dung_cau_hoi(index, cau)

        ttk.Button(
            self, text="Nộp bài và chấm điểm", command=self._nop_bai
        ).pack(anchor="e", pady=(8, 0))

    def _dung_cau_hoi(self, index, cau):
        frame = ttk.LabelFrame(
            self.questions_frame,
            text=(
                f"Câu {index} — {cau.topic_id} — {cau.muc_do} "
                f"— {cau.diem:g} điểm"
            ),
            padding=8,
        )
        frame.pack(fill="x", pady=5)
        ttk.Label(
            frame, text=cau.noi_dung, wraplength=800, justify="left"
        ).pack(anchor="w", pady=(0, 5))

        thu_tu = self.exam.thu_tu_phuong_an.get(cau.id, [])
        phuong_an = sorted(
            cau.options,
            key=lambda pa: thu_tu.index(pa.id) if pa.id in thu_tu else len(thu_tu),
        )

        if cau.LOAI == "single":
            answer = tk.StringVar(value="")
            self.answer_vars[cau.id] = ("single", answer)
            for option in phuong_an:
                ttk.Radiobutton(
                    frame,
                    text=option.noi_dung,
                    variable=answer,
                    value=option.id,
                ).pack(anchor="w")
        elif cau.LOAI == "multiple":
            answers = {}
            self.answer_vars[cau.id] = ("multiple", answers)
            for option in phuong_an:
                selected = tk.BooleanVar(value=False)
                answers[option.id] = selected
                ttk.Checkbutton(
                    frame, text=option.noi_dung, variable=selected
                ).pack(anchor="w")
        elif cau.LOAI == "fill":
            answer = tk.StringVar()
            self.answer_vars[cau.id] = ("fill", answer)
            ttk.Entry(frame, textvariable=answer, width=60).pack(
                anchor="w", fill="x"
            )
        else:
            raise ValueError(f"Loại câu hỏi không được hỗ trợ: {cau.LOAI}")

    def _nop_bai(self):
        bai_lam = {}
        for question_id, (question_type, values) in self.answer_vars.items():
            if question_type == "multiple":
                bai_lam[question_id] = [
                    option_id
                    for option_id, selected in values.items()
                    if selected.get()
                ]
            else:
                bai_lam[question_id] = values.get().strip()
        self.on_submit(bai_lam)

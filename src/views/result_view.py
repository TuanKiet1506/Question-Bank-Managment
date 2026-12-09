# -*- coding: utf-8 -*-
"""Bảng kết quả và biểu đồ tỷ lệ đúng theo chủ đề."""

import tkinter as tk
from tkinter import ttk


class ResultView(ttk.Frame):
    """Hiển thị danh sách kết quả chấm điểm."""

    def __init__(self, parent):
        super().__init__(parent)
        ttk.Label(self, text="Kết quả làm bài", font=("Arial", 12, "bold")).pack(anchor="w", padx=8, pady=8)
        self.bang = ttk.Treeview(self, columns=("ma", "de", "thi_sinh", "diem", "thoi_gian"),
                                 show="headings", height=8)
        for cot, nhan in [("ma", "Mã"), ("de", "Mã đề"), ("thi_sinh", "Thí sinh"),
                         ("diem", "Điểm"), ("thoi_gian", "Thời gian")]:
            self.bang.heading(cot, text=nhan)
            self.bang.column(cot, width=120)
        self.bang.pack(fill="x", padx=8)
        self.bang.bind("<<TreeviewSelect>>", self.hien_bieu_do)
        ttk.Label(self, text="Tỷ lệ đúng theo chủ đề").pack(anchor="w", padx=8, pady=(12, 0))
        self.bieu_do = tk.Canvas(self, height=250, background="white")
        self.bieu_do.pack(fill="both", expand=True, padx=8, pady=8)
        self.ket_qua = []
        self.bieu_do.create_text(20, 25, text="Chưa có kết quả chấm điểm.", anchor="w")

    def hien_ket_qua(self, danh_sach):
        """Đưa danh sách Result lên bảng."""
        self.ket_qua = danh_sach
        for dong in self.bang.get_children():
            self.bang.delete(dong)
        for vi_tri, ket_qua in enumerate(danh_sach):
            self.bang.insert("", "end", iid=str(vi_tri), values=(
                ket_qua.id, ket_qua.exam_id, ket_qua.thi_sinh,
                ket_qua.diem, ket_qua.thoi_gian))
        self.bieu_do.delete("all")
        if not danh_sach:
            self.bieu_do.create_text(20, 25, text="Chưa có kết quả chấm điểm.", anchor="w")

    def hien_bieu_do(self, event=None):
        """Vẽ cột tỷ lệ đúng của từng chủ đề trong kết quả được chọn."""
        self.bieu_do.delete("all")
        chon = self.bang.selection()
        if not chon:
            return
        ket_qua = self.ket_qua[int(chon[0])]
        thong_ke = ket_qua.thong_ke_chu_de()
        if not thong_ke:
            self.bieu_do.create_text(20, 25, text="Chưa có thống kê theo chủ đề.", anchor="w")
            return
        chieu_rong = max(self.bieu_do.winfo_width() - 220, 100)
        y = 20
        for ma_chu_de, so_lieu in thong_ke.items():
            ty_le = so_lieu["ty_le_dung"]
            self.bieu_do.create_text(10, y + 13, text=ma_chu_de, anchor="w")
            self.bieu_do.create_rectangle(110, y, 110 + chieu_rong * ty_le / 100,
                                          y + 26, fill="steelblue")
            self.bieu_do.create_text(120 + chieu_rong, y + 13,
                                     text=f"{ty_le:.0f}%", anchor="w")
            y += 42

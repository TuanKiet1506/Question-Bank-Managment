# -*- coding: utf-8 -*-
"""Màn hình đăng nhập của QuestionQuizz."""

import tkinter as tk
from tkinter import ttk, messagebox


class LoginWindow(tk.Tk):
    """Nhận tên đăng nhập và mật khẩu."""

    def __init__(self, quan_ly):
        super().__init__()
        self.quan_ly = quan_ly
        self.nguoi_dung = None
        self.title("Đăng nhập QuestionQuizz")
        self.geometry("620x370")
        self.resizable(False, False)
        self.tao_giao_dien()

    def tao_giao_dien(self):
        """Tạo tiêu đề có màu và hai ô nhập liệu."""
        dau_trang = tk.Frame(self, background="#2763a5", height=120)
        dau_trang.pack(fill="x")
        dau_trang.pack_propagate(False)
        tk.Label(dau_trang, text="Chào mừng quay trở lại\nvới QuestionQuizz",
                 font=("Arial", 21, "bold"), fg="white", bg="#2763a5").pack(expand=True)

        khung = ttk.Frame(self, padding=30)
        khung.pack(fill="both", expand=True)
        ttk.Label(khung, text="Tên đăng nhập:").grid(row=0, column=0, sticky="w", pady=9)
        self.o_ten = ttk.Entry(khung, width=32)
        self.o_ten.grid(row=0, column=1, pady=9)
        ttk.Label(khung, text="Mật khẩu:").grid(row=1, column=0, sticky="w", pady=9)
        self.o_mat_khau = ttk.Entry(khung, width=32, show="*")
        self.o_mat_khau.grid(row=1, column=1, pady=9)
        ttk.Button(khung, text="Đăng nhập", command=self.dang_nhap).grid(
            row=2, column=0, columnspan=2, pady=18)
        self.bind("<Return>", lambda event: self.dang_nhap())
        self.o_ten.focus_set()

    def dang_nhap(self):
        """Kiểm tra tài khoản rồi chuyển sang màn hình theo quyền."""
        try:
            nguoi_dung = self.quan_ly.dang_nhap(self.o_ten.get(), self.o_mat_khau.get())
        except (ValueError, KeyError):
            nguoi_dung = None
        if nguoi_dung is None:
            messagebox.showerror("Đăng nhập thất bại", "Tên đăng nhập hoặc mật khẩu không đúng.")
            self.o_mat_khau.delete(0, "end")
            return
        self.nguoi_dung = nguoi_dung
        self.destroy()

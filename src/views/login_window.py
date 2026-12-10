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
        mat_khau = self.o_mat_khau.get()
        try:
            nguoi_dung = self.quan_ly.dang_nhap(self.o_ten.get(), mat_khau)
        except (ValueError, KeyError):
            nguoi_dung = None
        if nguoi_dung is None:
            messagebox.showerror("Đăng nhập thất bại", "Tên đăng nhập hoặc mật khẩu không đúng.")
            self.o_mat_khau.delete(0, "end")
            return
        # Tài khoản mới phải đổi mật khẩu ban đầu trước khi vào màn hình chính.
        if nguoi_dung.get("can_doi_mat_khau", False):
            if not self.doi_mat_khau_lan_dau(nguoi_dung["ten"], mat_khau):
                self.o_mat_khau.delete(0, "end")
                return
        self.nguoi_dung = nguoi_dung
        self.destroy()

    def doi_mat_khau_lan_dau(self, ten, mat_khau_ban_dau):
        """Hiện form bắt buộc đổi mật khẩu; trả về True khi đổi thành công."""
        cua_so = tk.Toplevel(self)
        cua_so.title("Đổi mật khẩu lần đầu")
        cua_so.resizable(False, False)
        cua_so.transient(self)
        khung = ttk.Frame(cua_so, padding=20)
        khung.pack()
        ttk.Label(khung, text="Bạn phải đổi mật khẩu ban đầu trước khi sử dụng.").grid(
            row=0, column=0, columnspan=2, pady=(0, 15))
        ttk.Label(khung, text="Mật khẩu mới:").grid(row=1, column=0, sticky="w", pady=5)
        o_moi = ttk.Entry(khung, width=28, show="*")
        o_moi.grid(row=1, column=1, pady=5)
        ttk.Label(khung, text="Nhập lại mật khẩu:").grid(row=2, column=0, sticky="w", pady=5)
        o_nhap_lai = ttk.Entry(khung, width=28, show="*")
        o_nhap_lai.grid(row=2, column=1, pady=5)

        self.da_doi_mat_khau = False

        def xac_nhan():
            """Kiểm tra hai ô rồi lưu mật khẩu mới."""
            mat_khau_moi = o_moi.get()
            if mat_khau_moi != o_nhap_lai.get():
                messagebox.showerror("Không thể đổi mật khẩu", "Hai mật khẩu mới không khớp.", parent=cua_so)
                return
            try:
                self.quan_ly.doi_mat_khau(ten, mat_khau_ban_dau, mat_khau_moi)
            except ValueError as loi:
                messagebox.showerror("Không thể đổi mật khẩu", str(loi), parent=cua_so)
                return
            self.da_doi_mat_khau = True
            cua_so.destroy()

        ttk.Button(khung, text="Đổi mật khẩu", command=xac_nhan).grid(
            row=3, column=0, columnspan=2, pady=(15, 0))
        cua_so.bind("<Return>", lambda event: xac_nhan())
        cua_so.grab_set()
        o_moi.focus_set()
        self.wait_window(cua_so)
        return self.da_doi_mat_khau

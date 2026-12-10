# -*- coding: utf-8 -*-
"""Trang quản lý tài khoản cho admin."""

from tkinter import ttk, messagebox
from src.services.auth import MAT_KHAU_MAC_DINH


class AccountView(ttk.Frame):
    """Cho admin tạo và xóa tài khoản."""

    def __init__(self, parent, quan_ly, ten_admin):
        super().__init__(parent)
        self.quan_ly = quan_ly
        self.ten_admin = ten_admin
        ttk.Label(self, text="Quản lý tài khoản", font=("Arial", 12, "bold")).pack(
            anchor="w", padx=8, pady=8)
        form = ttk.LabelFrame(self, text="Thêm tài khoản", padding=8)
        form.pack(fill="x", padx=8, pady=5)
        ttk.Label(form, text="Tên đăng nhập:").grid(row=0, column=0, padx=5, pady=5)
        self.o_ten = ttk.Entry(form, width=25)
        self.o_ten.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(form, text="Quyền:").grid(row=0, column=2, padx=5, pady=5)
        self.o_quyen = ttk.Combobox(
            form, state="readonly", width=18,
            values=("Sinh viên", "Giảng viên", "Admin")
        )
        self.o_quyen.current(0)
        self.o_quyen.grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(form, text="Tạo tài khoản", command=self.them_tai_khoan).grid(
            row=0, column=4, padx=8, pady=5)
        ttk.Label(form, text=f"Mật khẩu ban đầu: {MAT_KHAU_MAC_DINH} (phải đổi ở lần đăng nhập đầu).").grid(
            row=1, column=0, columnspan=5, sticky="w", padx=5)

        self.bang = ttk.Treeview(self, columns=("ten", "quyen"), show="headings")
        self.bang.heading("ten", text="Tên đăng nhập")
        self.bang.heading("quyen", text="Quyền")
        self.bang.pack(fill="both", expand=True, padx=8)
        nut = ttk.Frame(self)
        nut.pack(fill="x", padx=8, pady=8)
        ttk.Button(nut, text="Xóa tài khoản", command=self.xoa_tai_khoan).pack(side="left", padx=3)
        self.lam_moi()

    def lam_moi(self):
        """Hiển thị danh sách tên và quyền, không hiện mật khẩu."""
        for dong in self.bang.get_children():
            self.bang.delete(dong)
        for tai_khoan in self.quan_ly.tai_khoan:
            self.bang.insert("", "end", iid=tai_khoan["ten"],
                            values=(tai_khoan["ten"], tai_khoan["quyen"]))

    def them_tai_khoan(self):
        """Tạo tài khoản theo form với mật khẩu ban đầu cố định."""
        ten = self.o_ten.get().strip()
        quyen_chon = self.o_quyen.get()
        cac_quyen = {"Sinh viên": "sinh_vien", "Giảng viên": "giang_vien", "Admin": "admin"}
        quyen = cac_quyen.get(quyen_chon)
        if quyen is None:
            messagebox.showerror("Không thể thêm tài khoản", "Vui lòng chọn quyền.")
            return
        try:
            self.quan_ly.them_tai_khoan_mac_dinh(ten, quyen)
        except ValueError as loi:
            messagebox.showerror("Không thể thêm tài khoản", str(loi))
            return
        self.lam_moi()
        self.o_ten.delete(0, "end")
        messagebox.showinfo(
            "Đã tạo tài khoản",
            "Tên đăng nhập: " + ten + "\nMật khẩu ban đầu: " + MAT_KHAU_MAC_DINH +
            "\n\nNgười dùng phải đổi mật khẩu khi đăng nhập lần đầu."
        )

    def xoa_tai_khoan(self):
        """Xóa tài khoản được chọn sau khi xác nhận."""
        chon = self.bang.selection()
        if not chon:
            messagebox.showinfo("Thông báo", "Hãy chọn một tài khoản.")
            return
        ten = chon[0]
        if ten == self.ten_admin:
            messagebox.showerror("Không thể xóa", "Không thể xóa tài khoản đang đăng nhập.")
            return
        if not messagebox.askyesno("Xác nhận", "Xóa tài khoản " + ten + "?"):
            return
        try:
            self.quan_ly.xoa_tai_khoan(ten)
        except ValueError as loi:
            messagebox.showerror("Không thể xóa", str(loi))
            return
        self.lam_moi()

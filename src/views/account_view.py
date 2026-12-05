# -*- coding: utf-8 -*-
"""Trang quản lý tài khoản cho admin."""

from tkinter import ttk, simpledialog, messagebox


class AccountView(ttk.Frame):
    """Cho admin tạo và xóa tài khoản."""

    def __init__(self, parent, quan_ly, ten_admin):
        super().__init__(parent)
        self.quan_ly = quan_ly
        self.ten_admin = ten_admin
        ttk.Label(self, text="Quản lý tài khoản", font=("Arial", 12, "bold")).pack(
            anchor="w", padx=8, pady=8)
        self.bang = ttk.Treeview(self, columns=("ten", "quyen"), show="headings")
        self.bang.heading("ten", text="Tên đăng nhập")
        self.bang.heading("quyen", text="Quyền")
        self.bang.pack(fill="both", expand=True, padx=8)
        nut = ttk.Frame(self)
        nut.pack(fill="x", padx=8, pady=8)
        ttk.Button(nut, text="Thêm tài khoản", command=self.them_tai_khoan).pack(side="left", padx=3)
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
        """Hỏi tên, mật khẩu và quyền rồi tạo tài khoản."""
        ten = simpledialog.askstring("Thêm tài khoản", "Tên đăng nhập:", parent=self)
        if ten is None:
            return
        mat_khau = simpledialog.askstring("Thêm tài khoản", "Mật khẩu:", show="*", parent=self)
        if mat_khau is None:
            return
        quyen = simpledialog.askstring("Thêm tài khoản", "Quyền (sinh_vien, giang_vien, admin):",
                                      parent=self)
        if quyen is None:
            return
        try:
            self.quan_ly.them_tai_khoan(ten, mat_khau, quyen.strip())
        except ValueError as loi:
            messagebox.showerror("Không thể thêm tài khoản", str(loi))
            return
        self.lam_moi()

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

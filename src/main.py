# -*- coding: utf-8 -*-
"""Điểm khởi động ứng dụng quản lý ngân hàng câu hỏi."""

import sys

# Đảm bảo in được tiếng Việt trên console Windows (tránh lỗi cp1252).
try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass


def main() -> None:
    """Hiện đăng nhập rồi mở trang theo quyền người dùng."""
    from src.services.auth import QuanLyTaiKhoan
    from src.views.login_window import LoginWindow
    from src.views.main_window import MainWindow

    quan_ly = QuanLyTaiKhoan()
    while True:
        dang_nhap = LoginWindow(quan_ly)
        dang_nhap.mainloop()
        if dang_nhap.nguoi_dung is None:
            break
        cua_so = MainWindow(dang_nhap.nguoi_dung, quan_ly)
        cua_so.mainloop()
        if not cua_so.dang_xuat:
            break


if __name__ == "__main__":
    main()

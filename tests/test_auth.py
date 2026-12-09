# -*- coding: utf-8 -*-
"""Kiểm tra đăng nhập, đổi mật khẩu và quản lý tài khoản."""

import tempfile
from pathlib import Path

from src.services.auth import QuanLyTaiKhoan


def test_dang_nhap_ba_quyen():
    """Ba tài khoản mẫu vào đúng quyền; sai mật khẩu không đăng nhập được."""
    with tempfile.TemporaryDirectory() as thu_muc:
        tep = Path(thu_muc) / "accounts.json"
        quan_ly = QuanLyTaiKhoan(tep)
        assert quan_ly.dang_nhap("admin", "admin123")["quyen"] == "admin"
        assert quan_ly.dang_nhap("giangvien", "giangvien123")["quyen"] == "giang_vien"
        assert quan_ly.dang_nhap("sinhvien", "sinhvien123")["quyen"] == "sinh_vien"
        assert quan_ly.dang_nhap("admin", "sai") is None
        assert quan_ly.dang_nhap("khongco", "admin123") is None
        assert "admin123" not in tep.read_text(encoding="utf-8")


def test_doi_mat_khau_va_luu():
    """Mật khẩu mới vẫn dùng được sau khi đọc lại file."""
    with tempfile.TemporaryDirectory() as thu_muc:
        tep = Path(thu_muc) / "accounts.json"
        quan_ly = QuanLyTaiKhoan(tep)
        quan_ly.doi_mat_khau("sinhvien", "sinhvien123", "matkhaumoi")
        quan_ly_moi = QuanLyTaiKhoan(tep)
        assert quan_ly_moi.dang_nhap("sinhvien", "sinhvien123") is None
        assert quan_ly_moi.dang_nhap("sinhvien", "matkhaumoi") is not None


def test_khong_xoa_admin_cuoi():
    """Luôn còn ít nhất một tài khoản admin."""
    with tempfile.TemporaryDirectory() as thu_muc:
        quan_ly = QuanLyTaiKhoan(Path(thu_muc) / "accounts.json")
        try:
            quan_ly.xoa_tai_khoan("admin")
            assert False
        except ValueError:
            pass
        assert quan_ly.dang_nhap("admin", "admin123") is not None

# -*- coding: utf-8 -*-
"""Đăng nhập và lưu tài khoản đơn giản bằng file JSON."""

import hashlib
import hmac
import json
import secrets
from pathlib import Path


DUONG_DAN_TAI_KHOAN = Path(__file__).resolve().parents[2] / "data" / "accounts.json"
CAC_QUYEN = ("sinh_vien", "giang_vien", "admin")
MAT_KHAU_MAC_DINH = "123456"


class QuanLyTaiKhoan:
    """Quản lý tên đăng nhập, mật khẩu và quyền."""

    def __init__(self, duong_dan=DUONG_DAN_TAI_KHOAN):
        self.duong_dan = Path(duong_dan)
        self.tai_khoan = []
        if self.duong_dan.exists():
            with self.duong_dan.open("r", encoding="utf-8") as tep:
                self.tai_khoan = json.load(tep)
        else:
            # Ba tài khoản mẫu chỉ được tạo ở lần chạy đầu tiên.
            self.them_tai_khoan("admin", "admin123", "admin")
            self.them_tai_khoan("giangvien", "giangvien123", "giang_vien")
            self.them_tai_khoan("sinhvien", "sinhvien123", "sinh_vien")

    def luu(self):
        """Ghi danh sách tài khoản xuống file JSON."""
        self.duong_dan.parent.mkdir(parents=True, exist_ok=True)
        with self.duong_dan.open("w", encoding="utf-8") as tep:
            json.dump(self.tai_khoan, tep, ensure_ascii=False, indent=2)

    def tim_tai_khoan(self, ten):
        """Tìm tài khoản theo tên đăng nhập."""
        for tai_khoan in self.tai_khoan:
            if tai_khoan["ten"] == ten:
                return tai_khoan
        return None

    def ma_hoa_mat_khau(self, mat_khau, muoi):
        """Tạo mã kiểm tra mật khẩu, không lưu mật khẩu gốc."""
        du_lieu = hashlib.pbkdf2_hmac("sha256", mat_khau.encode("utf-8"),
                                       bytes.fromhex(muoi), 120000)
        return du_lieu.hex()

    def them_tai_khoan(self, ten, mat_khau, quyen, can_doi_mat_khau=False):
        """Tạo tài khoản mới nếu tên chưa được dùng."""
        ten = ten.strip()
        if not ten or not mat_khau:
            raise ValueError("Tên đăng nhập và mật khẩu không được để trống.")
        if quyen not in CAC_QUYEN:
            raise ValueError("Quyền không hợp lệ.")
        if self.tim_tai_khoan(ten) is not None:
            raise ValueError("Tên đăng nhập đã tồn tại.")
        muoi = secrets.token_hex(16)
        self.tai_khoan.append({"ten": ten, "quyen": quyen, "muoi": muoi,
                              "mat_khau": self.ma_hoa_mat_khau(mat_khau, muoi),
                              "can_doi_mat_khau": can_doi_mat_khau})
        self.luu()

    def them_tai_khoan_mac_dinh(self, ten, quyen):
        """Tạo tài khoản với mật khẩu 123456 và yêu cầu đổi ở lần đầu."""
        self.them_tai_khoan(ten, MAT_KHAU_MAC_DINH, quyen, can_doi_mat_khau=True)

    def dang_nhap(self, ten, mat_khau):
        """Trả về tài khoản khi tên và mật khẩu đúng."""
        tai_khoan = self.tim_tai_khoan(ten.strip())
        if tai_khoan is None:
            return None
        ma_nhap = self.ma_hoa_mat_khau(mat_khau, tai_khoan["muoi"])
        if hmac.compare_digest(ma_nhap, tai_khoan["mat_khau"]):
            return tai_khoan
        return None

    def doi_mat_khau(self, ten, mat_khau_cu, mat_khau_moi):
        """Đổi mật khẩu khi người dùng nhập đúng mật khẩu cũ."""
        if self.dang_nhap(ten, mat_khau_cu) is None:
            raise ValueError("Mật khẩu hiện tại không đúng.")
        if len(mat_khau_moi) < 8:
            raise ValueError("Mật khẩu mới phải có ít nhất 8 ký tự.")
        if mat_khau_moi == mat_khau_cu:
            raise ValueError("Mật khẩu mới phải khác mật khẩu cũ.")
        tai_khoan = self.tim_tai_khoan(ten)
        muoi = secrets.token_hex(16)
        tai_khoan["muoi"] = muoi
        tai_khoan["mat_khau"] = self.ma_hoa_mat_khau(mat_khau_moi, muoi)
        tai_khoan["can_doi_mat_khau"] = False
        self.luu()

    def xoa_tai_khoan(self, ten):
        """Xóa tài khoản; luôn giữ lại ít nhất một admin."""
        tai_khoan = self.tim_tai_khoan(ten)
        if tai_khoan is None:
            raise ValueError("Không tìm thấy tài khoản.")
        if tai_khoan["quyen"] == "admin":
            so_admin = 0
            for nguoi in self.tai_khoan:
                if nguoi["quyen"] == "admin":
                    so_admin += 1
            if so_admin == 1:
                raise ValueError("Không thể xóa admin cuối cùng.")
        self.tai_khoan.remove(tai_khoan)
        self.luu()

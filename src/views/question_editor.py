# -*- coding: utf-8 -*-
"""
Giao dien soan cau hoi - QuestionEditor

Can co cac entity:
Subject, Topic, Option, CauHoiMotDapAn,
CauHoiNhieuDapAn, CauHoiDienKhuyet
va QuestionBank trong src/services/question_bank.py.
"""
import tkinter as tk
import random
from tkinter import ttk, messagebox

from src.models.entities import (
    Option,
    CauHoiMotDapAn,
    CauHoiNhieuDapAn,
    CauHoiDienKhuyet,
    dem_cho_trong
)


class QuestionEditor(tk.Frame):
    """Giao dien dung chung cho them moi va chinh sua cau hoi."""

    def __init__(self, parent, question_bank, sau_khi_luu=None):
        super().__init__(parent, padx=12, pady=12)
        self.bank = question_bank
        self.sau_khi_luu = sau_khi_luu
        self.dang_sua = False
        self.ds_phuong_an = []

        self._tao_giao_dien()
        self._nap_chu_de()
        self.lam_moi()

    # --------------------------------------------------
    # TAO GIAO DIEN
    # --------------------------------------------------
    def _tao_giao_dien(self):
        ttk.Label(
            self, text="QUẢN LÝ CÂU HỎI",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 12))

        khung_thong_tin = ttk.LabelFrame(
            self, text="Thông tin câu hỏi", padding=10
        )
        khung_thong_tin.pack(fill="x", pady=5)

        ttk.Label(khung_thong_tin, text="Mã câu hỏi (tự tạo):").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.txt_ma = ttk.Entry(khung_thong_tin, width=25)
        self.txt_ma.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(khung_thong_tin, text="Chủ đề:").grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )
        self.cbo_chu_de = ttk.Combobox(
            khung_thong_tin, width=28, state="readonly"
        )
        self.cbo_chu_de.grid(row=0, column=3, sticky="w", padx=5, pady=5)

        ttk.Label(khung_thong_tin, text="Mức độ:").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        self.cbo_muc_do = ttk.Combobox(
            khung_thong_tin, width=22, state="readonly",
            values=["De", "TrungBinh", "Kho"]
        )
        self.cbo_muc_do.set("De")
        self.cbo_muc_do.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(khung_thong_tin, text="Điểm:").grid(
            row=1, column=2, sticky="w", padx=5, pady=5
        )
        self.txt_diem = ttk.Entry(khung_thong_tin, width=12)
        self.txt_diem.insert(0, "1")
        self.txt_diem.grid(row=1, column=3, sticky="w", padx=5, pady=5)

        ttk.Label(self, text="Nội dung câu hỏi:").pack(anchor="w", pady=(8, 3))
        self.txt_noi_dung = tk.Text(self, height=4, wrap="word")
        self.txt_noi_dung.pack(fill="x")
        ttk.Label(
            self, text="Câu điền khuyết: dùng đúng 1 chỗ trống (___) để chỉ vị trí cần điền."
        ).pack(anchor="w", pady=(3, 0))

        khung_loai = ttk.Frame(self)
        khung_loai.pack(fill="x", pady=8)

        ttk.Label(khung_loai, text="Loại câu hỏi:").pack(side="left")
        self.cbo_loai = ttk.Combobox(
            khung_loai, width=25, state="readonly",
            values=[
                "Một đáp án (single)",
                "Nhiều đáp án (multiple)",
                "Điền khuyết (fill)"
            ]
        )
        self.cbo_loai.current(0)
        self.cbo_loai.pack(side="left", padx=8)
        self.cbo_loai.bind("<<ComboboxSelected>>", self._doi_loai_cau_hoi)

        self.khung_phuong_an = ttk.LabelFrame(
            self, text="Phương án trả lời", padding=8
        )
        self.khung_phuong_an.pack(fill="both", expand=True, pady=5)

        self.khung_nut = ttk.Frame(self)
        self.khung_nut.pack(fill="x", pady=10)

        ttk.Button(
            self.khung_nut, text="Thêm phương án",
            command=self.them_phuong_an
        ).pack(side="left", padx=3)

        ttk.Button(
            self.khung_nut, text="Xem trước",
            command=self.xem_truoc
        ).pack(side="left", padx=3)

        ttk.Button(
            self.khung_nut, text="Lưu câu hỏi",
            command=self.luu_cau_hoi
        ).pack(side="right", padx=3)

        ttk.Button(
            self.khung_nut, text="Làm mới",
            command=self.lam_moi
        ).pack(side="right", padx=3)

    # --------------------------------------------------
    # CHU DE
    # --------------------------------------------------
    def _nap_chu_de(self):
        self.map_chu_de = {}
        danh_sach = []

        for mon in self.bank.subjects:
            for chu_de in mon.chu_de:
                hien_thi = f"{chu_de.id} | {chu_de.ten_chu_de}"
                danh_sach.append(hien_thi)
                self.map_chu_de[hien_thi] = chu_de.id

        self.cbo_chu_de["values"] = danh_sach
        if danh_sach:
            self.cbo_chu_de.current(0)

    # --------------------------------------------------
    # QUAN LY PHUONG AN
    # --------------------------------------------------
    def _doi_loai_cau_hoi(self, event=None):
        """Doi cach nhap phuong an theo loai cau hoi."""
        loai = self._lay_loai()
        for widget in self.khung_phuong_an.winfo_children():
            widget.destroy()
        self.ds_phuong_an.clear()

        if loai == "fill":
            ttk.Label(
                self.khung_phuong_an,
                text="Đáp án cần điền:"
            ).pack(anchor="w")
            self._tao_mot_phuong_an(co_dap_an=True)
        else:
            ttk.Label(
                self.khung_phuong_an,
                text="Đánh dấu vào ô 'Đúng' cho đáp án chính xác."
            ).pack(anchor="w", pady=(0, 5))
            self._tao_mot_phuong_an()
            self._tao_mot_phuong_an()

    def _lay_loai(self):
        gia_tri = self.cbo_loai.get()
        if gia_tri.startswith("Nhiều"):
            return "multiple"
        if gia_tri.startswith("Điền"):
            return "fill"
        return "single"

    def _tao_mot_phuong_an(self, co_dap_an=False):
        dong = ttk.Frame(self.khung_phuong_an)
        dong.pack(fill="x", pady=3)

        bien_noi_dung = tk.StringVar()
        txt = ttk.Entry(dong, textvariable=bien_noi_dung)
        txt.pack(side="left", fill="x", expand=True, padx=(0, 8))

        bien_dung = tk.BooleanVar(value=co_dap_an)
        if self._lay_loai() != "fill":
            ttk.Checkbutton(
                dong, text="Đúng", variable=bien_dung
            ).pack(side="left")

        nut_xoa = ttk.Button(
            dong, text="Xóa",
            command=lambda: self._xoa_phuong_an(dong)
        )
        nut_xoa.pack(side="right", padx=4)

        self.ds_phuong_an.append({
            "khung": dong,
            "noi_dung": bien_noi_dung,
            "is_dung": bien_dung
        })

    def them_phuong_an(self):
        if self._lay_loai() == "fill":
            messagebox.showinfo(
                "Thông báo",
                "Câu hỏi điền khuyết chỉ nhập một đáp án."
            )
            return
        self._tao_mot_phuong_an()

    def _xoa_phuong_an(self, dong):
        if len(self.ds_phuong_an) <= 2 and self._lay_loai() != "fill":
            messagebox.showwarning(
                "Thông báo", "Cần giữ lại ít nhất 2 phương án."
            )
            return

        for i, phuong_an in enumerate(self.ds_phuong_an):
            if phuong_an["khung"] == dong:
                self.ds_phuong_an.pop(i)
                break
        dong.destroy()

    # --------------------------------------------------
    # LAY DU LIEU VA KIEM TRA
    # --------------------------------------------------
    def tao_ma_cau_hoi(self):
        """Tạo mã Q ngẫu nhiên chưa có trong ngân hàng câu hỏi."""
        while True:
            ma = "Q" + str(random.randint(1, 999999))
            if self.bank.tim_cau_hoi(ma) is None:
                return ma

    def _lay_du_lieu(self):
        ma = self.txt_ma.get().strip()
        noi_dung = self.txt_noi_dung.get("1.0", "end").strip()
        diem_text = self.txt_diem.get().strip()
        chu_de_hien_thi = self.cbo_chu_de.get()

        if not ma:
            raise ValueError("Không thể tạo mã câu hỏi.")
        if not chu_de_hien_thi:
            raise ValueError("Vui lòng chọn chủ đề.")
        if not noi_dung:
            raise ValueError("Vui lòng nhập nội dung câu hỏi.")

        try:
            diem = float(diem_text)
            if diem <= 0:
                raise ValueError
        except ValueError:
            raise ValueError("Điểm phải là số lớn hơn 0.")

        options = []
        for i, dong in enumerate(self.ds_phuong_an, start=1):
            noi_dung_pa = dong["noi_dung"].get().strip()
            if not noi_dung_pa:
                raise ValueError(f"Vui lòng nhập nội dung phương án {i}.")

            options.append(
                Option(
                    id=f"O{i}",
                    noi_dung=noi_dung_pa,
                    is_dung=dong["is_dung"].get()
                )
            )

        loai = self._lay_loai()
        if loai == "fill" and dem_cho_trong(noi_dung) != 1:
            raise ValueError("Câu điền khuyết phải có đúng 1 chỗ trống (___). Ví dụ: ___ là một vòng lặp vô hạn.")
        so_dap_an_dung = sum(1 for pa in options if pa.is_dung)

        if loai == "single" and so_dap_an_dung != 1:
            raise ValueError("Câu một đáp án phải chọn đúng 1 phương án.")
        if loai == "multiple" and so_dap_an_dung < 1:
            raise ValueError("Câu nhiều đáp án phải chọn ít nhất 1 đáp án đúng.")
        if loai == "fill":
            options[0].is_dung = True

        return ma, self.map_chu_de[chu_de_hien_thi], noi_dung, \
            self.cbo_muc_do.get(), diem, options, loai

    def _tao_doi_tuong_cau_hoi(self, du_lieu):
        ma, topic_id, noi_dung, muc_do, diem, options, loai = du_lieu

        if loai == "single":
            lop_cau_hoi = CauHoiMotDapAn
        elif loai == "multiple":
            lop_cau_hoi = CauHoiNhieuDapAn
        else:
            lop_cau_hoi = CauHoiDienKhuyet

        return lop_cau_hoi(
            ma, topic_id, noi_dung, muc_do, diem, options
        )

    # --------------------------------------------------
    # LUU / SUA
    # --------------------------------------------------
    def luu_cau_hoi(self):
        try:
            # Nếu một cửa sổ khác vừa dùng mã này, tạo mã mới trước khi lưu.
            if not self.dang_sua and self.bank.tim_cau_hoi(self.txt_ma.get()) is not None:
                self.txt_ma.configure(state="normal")
                self.txt_ma.delete(0, "end")
                self.txt_ma.insert(0, self.tao_ma_cau_hoi())
                self.txt_ma.configure(state="readonly")
            du_lieu = self._lay_du_lieu()
            cau_hoi = self._tao_doi_tuong_cau_hoi(du_lieu)

            if self.dang_sua:
                self.bank.sua_cau_hoi(self.txt_ma.get().strip(), cau_hoi)
                messagebox.showinfo("Thành công", "Đã cập nhật câu hỏi.")
            else:
                self.bank.them_cau_hoi(cau_hoi)
                messagebox.showinfo("Thành công", "Đã thêm câu hỏi.")

            if self.sau_khi_luu is not None:
                self.sau_khi_luu()
            self.lam_moi()

        except Exception as loi:
            # Khong xoa noi dung da nhap khi co loi.
            messagebox.showerror("Dữ liệu chưa hợp lệ", str(loi))

    def nap_de_sua(self, ma_cau_hoi):
        """Goi ham nay khi nguoi dung chon mot cau hoi can chinh sua."""
        cau = self.bank.tim_cau_hoi(ma_cau_hoi)
        if cau is None:
            messagebox.showerror("Lỗi", "Không tìm thấy câu hỏi.")
            return

        self.lam_moi(tao_ma=False)
        self.dang_sua = True

        self.txt_ma.configure(state="normal")
        self.txt_ma.delete(0, "end")
        self.txt_ma.insert(0, cau.id)
        self.txt_ma.configure(state="readonly")

        for hien_thi, ma_chu_de in self.map_chu_de.items():
            if ma_chu_de == cau.topic_id:
                self.cbo_chu_de.set(hien_thi)
                break

        self.cbo_muc_do.set(cau.muc_do)
        self.txt_diem.delete(0, "end")
        self.txt_diem.insert(0, str(cau.diem))
        self.txt_noi_dung.insert("1.0", cau.noi_dung)

        loai = getattr(cau, "LOAI", "single")
        if loai == "multiple":
            self.cbo_loai.set("Nhiều đáp án (multiple)")
        elif loai == "fill":
            self.cbo_loai.set("Điền khuyết (fill)")
        else:
            self.cbo_loai.set("Một đáp án (single)")

        self._doi_loai_cau_hoi()

        # Xoa cac dong mac dinh va nap lai phuong an cu.
        for dong in list(self.ds_phuong_an):
            dong["khung"].destroy()
        self.ds_phuong_an.clear()

        for pa in cau.options:
            self._tao_mot_phuong_an(co_dap_an=pa.is_dung)
            self.ds_phuong_an[-1]["noi_dung"].set(pa.noi_dung)

    # --------------------------------------------------
    # XEM TRUOC / LAM MOI
    # --------------------------------------------------
    def xem_truoc(self):
        try:
            du_lieu = self._lay_du_lieu()
            ma, topic_id, noi_dung, muc_do, diem, options, loai = du_lieu

            ket_qua = (
                f"Mã câu hỏi: {ma}\n"
                f"Chủ đề: {topic_id}\n"
                f"Mức độ: {muc_do}\n"
                f"Điểm: {diem}\n\n"
                f"Nội dung:\n{noi_dung}\n\n"
                "Các phương án:\n"
            )

            for i, pa in enumerate(options, start=1):
                dau = "[ĐÚNG]" if pa.is_dung else ""
                ket_qua += f"{i}. {pa.noi_dung} {dau}\n"

            messagebox.showinfo("Xem trước câu hỏi", ket_qua)

        except Exception as loi:
            messagebox.showerror("Không thể xem trước", str(loi))

    def lam_moi(self, tao_ma=True):
        """Xóa form và chuẩn bị mã mới khi thêm câu hỏi."""
        self.dang_sua = False

        self.txt_ma.configure(state="normal")
        self.txt_ma.delete(0, "end")
        if tao_ma:
            self.txt_ma.insert(0, self.tao_ma_cau_hoi())
        self.txt_ma.configure(state="readonly")
        self.txt_diem.delete(0, "end")
        self.txt_diem.insert(0, "1")
        self.txt_noi_dung.delete("1.0", "end")

        if self.cbo_chu_de["values"]:
            self.cbo_chu_de.current(0)

        self.cbo_muc_do.set("De")
        self.cbo_loai.set("Một đáp án (single)")
        self._doi_loai_cau_hoi()


# ------------------------------------------------------
# CHAY THU GIAO DIEN
# ------------------------------------------------------
if __name__ == "__main__":
    from pathlib import Path
    from src.utils.storage import load

    duong_dan = Path(__file__).resolve().parents[2] / "data" / "samples" / "question_bank_sample.json"
    ngan_hang = load(duong_dan)

    root = tk.Tk()
    root.title("Question Editor")
    root.geometry("850x700")

    giao_dien = QuestionEditor(root, ngan_hang)
    giao_dien.pack(fill="both", expand=True)

    root.mainloop()

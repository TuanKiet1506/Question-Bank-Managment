# -*- coding: utf-8 -*-
"""Giao diện chính của ngân hàng câu hỏi."""

import tkinter as tk
import json
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
import random

from src.models.entities import Subject, Topic
from src.services.question_bank import QuestionBank
from src.services.exam_generator import ExamGenerator
from src.services.exam_export import export_exam_txt, export_answer_key_txt
from src.services.grading import GradingService
from src.utils import storage
from src.views.result_view import ResultView
from src.views.account_view import AccountView
from src.views.question_editor import QuestionEditor
from src.views.exam_creation_view import ExamCreationView
from src.views.answer_entry_view import AnswerEntryView


class MainWindow(tk.Tk):
    """Cửa sổ quản lý môn, chủ đề và xem câu hỏi."""

    def __init__(self, nguoi_dung, quan_ly_tai_khoan):
        super().__init__()
        self.nguoi_dung = nguoi_dung
        self.quan_ly_tai_khoan = quan_ly_tai_khoan
        self.dang_xuat = False
        self.title("Hệ thống quản lý ngân hàng câu hỏi")
        self.geometry("1000x620")
        self.minsize(800, 500)
        self.bank = QuestionBank()
        self.duong_dan = Path(__file__).resolve().parents[2] / "data" / "question_bank.json"
        self.tu_khoa = tk.StringVar()
        self.mon_loc = tk.StringVar(value="Tất cả")
        self.chu_de_loc = tk.StringVar(value="Tất cả")
        self.muc_do_loc = tk.StringVar(value="Tất cả")
        du_lieu = self.duong_dan
        if not du_lieu.exists():
            du_lieu = Path(__file__).resolve().parents[2] / "data" / "samples" / "question_bank_sample.json"
        if du_lieu.exists():
            self.bank = storage.load(du_lieu)
        self.tao_giao_dien()
        # Phân quyền sinh viên có thể nằm ở đây
        if self.nguoi_dung["quyen"] != "sinh_vien":
            self.lam_moi_cay()
        self.cap_nhat_danh_sach_de()
        self.cap_nhat_hien_thi_ket_qua()

    def tao_giao_dien(self):
        """Tạo menu, thanh lọc, cây câu hỏi và ô chi tiết."""
        menu = tk.Menu(self)
        tep = tk.Menu(menu, tearoff=0)
        # Làm cho phần menu bên trên
        if self.nguoi_dung["quyen"] != "sinh_vien":
            tep.add_command(label="Mở ngân hàng...", command=self.mo_file)
            tep.add_command(label="Lưu", command=self.luu_file)
            tep.add_command(label="Lưu thành...", command=self.luu_file_moi)
            tep.add_separator()
        tep.add_command(label="Đổi mật khẩu", command=self.doi_mat_khau)
        tep.add_command(label="Đăng xuất", command=self.thoat_tai_khoan)
        tep.add_separator()
        tep.add_command(label="Thoát", command=self.destroy)
        menu.add_cascade(label="Tệp", menu=tep)
        self.config(menu=menu)

        ## Làm cho phần xin chào người dùng
        ten_quyen = {"sinh_vien": "Sinh viên", "giang_vien": "Giảng viên", "admin": "Admin"}
        ttk.Label(self, text="Xin chào " + self.nguoi_dung["ten"] +
                  "  |  Quyền: " + ten_quyen[self.nguoi_dung["quyen"]],
                  font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=(8, 0))
        ## ------------------------------------------
        ## Chia tab
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=8, pady=8)
        self.tabs = tabs
        ## ------------------------------------------
        ## Nếu là sinh viên thì các tab sẽ như thế nào ?
        if self.nguoi_dung["quyen"] == "sinh_vien":
            trang_lam_bai = ttk.Frame(tabs)
            tabs.add(trang_lam_bai, text="Làm bài")
            self.tao_danh_sach_de(trang_lam_bai)
            self.trang_ket_qua = ResultView(tabs)
            tabs.add(self.trang_ket_qua, text="Kết quả của tôi")
            self.trang_thai = ttk.Label(self, text="Tài khoản sinh viên: " + self.nguoi_dung["ten"])
            self.trang_thai.pack(fill="x", padx=8, pady=4)
            return
        trang = ttk.Frame(tabs)  # Tạo một trang trống
        tabs.add(trang, text="Ngân hàng câu hỏi") # Add trang trống và nằm trong tab gọi là "Ngân hàng câu hỏi"
        self.trang_tao_de = ExamCreationView(tabs, self.bank, self.them_de_moi)
        tabs.add(self.trang_tao_de, text="Tạo đề")
        self.trang_de_da_tao = ttk.Frame(tabs)
        tabs.add(self.trang_de_da_tao, text="Đề đã tạo")
        self.tao_danh_sach_de(self.trang_de_da_tao)
        # Tạo trang kết quả và thêm vào tabs
        self.trang_ket_qua = ResultView(tabs)
        tabs.add(self.trang_ket_qua, text="Kết quả")

        # Chuyển tab trang admin
        if self.nguoi_dung["quyen"] == "admin":
            self.trang_tai_khoan = AccountView(tabs, self.quan_ly_tai_khoan,
                                               self.nguoi_dung["ten"])
            tabs.add(self.trang_tai_khoan, text="Tài khoản")
        # Tạo một khung nằm bên trong trang tên là loc
        loc = ttk.Frame(trang)
        loc.pack(fill="x", pady=5)
        # -------------------------
        # Ô tìm kiếm
        ttk.Label(loc, text="Tìm:").pack(side="left")
        ttk.Entry(loc, textvariable=self.tu_khoa, width=25).pack(side="left", padx=5)
        # -------------------------
        # Ô lọc môn
        ttk.Label(loc, text="Môn:").pack(side="left")
        self.hop_mon = ttk.Combobox(loc, textvariable=self.mon_loc, width=22, state="readonly")
        self.hop_mon.pack(side="left", padx=5)
        # -------------------------
        # Ô lọc chủ đề
        ttk.Label(loc, text="Chủ đề:").pack(side="left")
        self.hop_chu_de = ttk.Combobox(loc, textvariable=self.chu_de_loc, width=20, state="readonly")
        self.hop_chu_de.pack(side="left", padx=5)
        # -------------------------
        # Ô lọc mức độ
        ttk.Label(loc, text="Mức độ:").pack(side="left")
        self.hop_muc_do = ttk.Combobox(loc, textvariable=self.muc_do_loc, width=12,
                state="readonly", values=["Tất cả", "De", "TrungBinh", "Kho"])
        self.hop_muc_do.pack(side="left", padx=5)
        # -------------------------
        # Dùng để xóa lọc và reset lại các combobox
        # Tự động lọc lại danh sách ngay lập tức khi chọn hoặc tìm từ khóa
        ttk.Button(loc, text="Xóa lọc", command=self.xoa_loc).pack(side="left")
        self.hop_mon.bind("<<ComboboxSelected>>", lambda event: self.lam_moi_cay())
        self.hop_chu_de.bind("<<ComboboxSelected>>", lambda event: self.lam_moi_cay())
        self.hop_muc_do.bind("<<ComboboxSelected>>", lambda event: self.lam_moi_cay())
        self.tu_khoa.trace_add("write", lambda *args: self.lam_moi_cay())
        # -------------------------
        # Chia làm 2 khung trái và phải
        khung = ttk.Panedwindow(trang, orient="horizontal")
        khung.pack(fill="both", expand=True)
        trai = ttk.Frame(khung)
        phai = ttk.Frame(khung)
        khung.add(trai, weight=1) #-> 1,2 là chia tỉ lệ chiếm 1/3 và 2/3
        khung.add(phai, weight=2)
        # -------------------------
        self.cay = ttk.Treeview(trai, columns=("ma",), show="tree headings")
        self.cay.heading("#0", text="Môn / Chủ đề / Câu hỏi")
        self.cay.heading("ma", text="Mã")
        self.cay.column("#0", width=270)
        self.cay.column("ma", width=65, stretch=False)
        # Khi dùng chuột nhấn lăn chuột xuống
        cuon = ttk.Scrollbar(trai, orient="vertical", command=self.cay.yview)
        # Khi dùng con lăn chuột để lăn
        self.cay.configure(yscrollcommand=cuon.set)
        # -------------------------
        # Sắp xếp vị trí -> Cây ở trái, cuộn ở phải
        self.cay.pack(side="left", fill="both", expand=True)
        cuon.pack(side="right", fill="y")
        # Bắt sự kiện khi người dùng chọn vào cây thì hiển thị
        self.cay.bind("<<TreeviewSelect>>", self.hien_chi_tiet)
        # ---------------------------
        nut = ttk.Frame(trang)
        nut.pack(fill="x", pady=5)
        ttk.Button(nut, text="Thêm môn", command=self.them_mon).pack(side="left", padx=3)
        ttk.Button(nut, text="Thêm chủ đề", command=self.them_chu_de).pack(side="left", padx=3)
        ttk.Button(nut, text="Thêm câu hỏi", command=self.them_cau_hoi).pack(side="left", padx=3)
        ttk.Button(nut, text="Sửa mục", command=self.sua_muc).pack(side="left", padx=3)
        ttk.Button(nut, text="Xóa mục", command=self.xoa_muc).pack(side="left", padx=3)
        ttk.Label(phai, text="Chi tiết", font=("Arial", 12, "bold")).pack(anchor="w", padx=8, pady=8)
        self.chi_tiet = tk.Text(phai, wrap="word", state="disabled")
        self.chi_tiet.pack(fill="both", expand=True, padx=8, pady=8)
        self.trang_thai = ttk.Label(self, text="Chọn Tệp > Mở ngân hàng để bắt đầu.")
        self.trang_thai.pack(fill="x", padx=8, pady=4)

    def xoa_loc(self):
        """Đưa bộ lọc về mặc định."""
        self.tu_khoa.set("")
        self.mon_loc.set("Tất cả")
        self.chu_de_loc.set("Tất cả")
        self.muc_do_loc.set("Tất cả")
        self.lam_moi_cay()

    def lam_moi_cay(self):
        """Vẽ lại cây theo môn, độ khó và từ khóa."""
        for dong in self.cay.get_children():
            self.cay.delete(dong)
        #---------------------------------
        gia_tri_mon = ["Tất cả"]
        for mon in self.bank.subjects:
            gia_tri_mon.append(mon.id + " - " + mon.ten_mon)
        #---------------------------------
        # Gán giá trị các môn vào bộ lọc
        self.hop_mon["values"] = gia_tri_mon
        # Nếu trong trường hợp mở file mới -> Mà trong file ko có môn đó
        # Reset về tất cả
        if self.mon_loc.get() not in gia_tri_mon:
            self.mon_loc.set("Tất cả")
        gia_tri_chu_de = ["Tất cả"]
        # ----------------------------------------
        for mon in self.bank.subjects:
            if self.mon_loc.get() == "Tất cả" or self.mon_loc.get() == mon.id + " - " + mon.ten_mon:
                for chu_de in mon.chu_de:
                    gia_tri_chu_de.append(chu_de.id + " - " + chu_de.ten_chu_de)
        self.hop_chu_de["values"] = gia_tri_chu_de
        if self.chu_de_loc.get() not in gia_tri_chu_de:
            self.chu_de_loc.set("Tất cả")
        #----------------------------------------
        # Bắt đầu vẽ cây
        # Xét xem môn được chọn là môn gì, chỉ vẽ môn được chọn trong bộ lọc
        # Môn không chọn thì không vẽ
        for mon in self.bank.subjects:
            if self.mon_loc.get() != "Tất cả" and self.mon_loc.get() != mon.id + " - " + mon.ten_mon:
                continue
            ma_mon = "mon:" + mon.id
            self.cay.insert("", "end", iid=ma_mon, text=mon.ten_mon, values=(mon.id,), open=True)
            for chu_de in mon.chu_de:
                if self.chu_de_loc.get() != "Tất cả" and self.chu_de_loc.get() != chu_de.id + " - " + chu_de.ten_chu_de:
                    continue
                ma_chu_de = "chu_de:" + chu_de.id
                self.cay.insert(ma_mon, "end", iid=ma_chu_de,
                                text=chu_de.ten_chu_de, values=(chu_de.id,), open=True)
                for cau in chu_de.cau_hoi:
                    if self.muc_do_loc.get() != "Tất cả" and cau.muc_do != self.muc_do_loc.get():
                        continue
                    tu_khoa = self.tu_khoa.get().strip().lower()
                    if tu_khoa and tu_khoa not in cau.noi_dung.lower() and tu_khoa not in cau.id.lower():
                        continue
                    self.cay.insert(ma_chu_de, "end", iid="cau:" + cau.id,
                                    text=cau.noi_dung, values=(cau.id,))
        self.trang_thai.config(text=f"{len(self.bank.subjects)} môn, "
                              f"{len(self.bank._tat_ca_cau_hoi())} câu hỏi")

    def muc_duoc_chon(self):
        """Lấy loại mục và mã của dòng đang chọn."""
        chon = self.cay.selection()
        if not chon:
            messagebox.showinfo("Thông báo", "Hãy chọn một mục trong cây.")
            return None, None
        return chon[0].split(":", 1)

    def hien_chi_tiet(self, event=None):
        """Hiển thị thông tin của mục được chọn."""
        chon = self.cay.selection()
        if not chon:
            return
        loai, ma = chon[0].split(":", 1)
        if loai == "mon":
            mon = self.bank.tim_mon(ma)
            dong = ["Môn: " + mon.ten_mon, "Mã: " + mon.id, "Mô tả: " + mon.mo_ta]
        elif loai == "chu_de":
            chu_de = self.bank.tim_chu_de(ma)
            dong = ["Chủ đề: " + chu_de.ten_chu_de, "Mã: " + chu_de.id,
                    "Mã môn: " + chu_de.subject_id]
        else:
            cau = self.bank.tim_cau_hoi(ma)
            dong = ["Câu hỏi " + cau.id + ": " + cau.noi_dung,
                    f"Loại: {cau.LOAI}    Mức độ: {cau.muc_do}    Điểm: {cau.diem}", ""]
            for pa in cau.options:
                dau = "✓" if pa.is_dung else " "
                dong.append(f"[{dau}] {pa.id}. {pa.noi_dung}")
        self.chi_tiet.config(state="normal")
        self.chi_tiet.delete("1.0", "end")
        self.chi_tiet.insert("1.0", "\n".join(dong))
        self.chi_tiet.config(state="disabled")

    def tao_ma(self, loai):
        """Tạo mã ngẫu nhiên chưa có trong ngân hàng."""
        while True:
            so = random.randint(1, 999999)
            if loai == "mon":
                ma = "S" + str(so)
                if self.bank.tim_mon(ma) is None:
                    return ma
            else:
                ma = "T" + str(so)
                if self.bank.tim_chu_de(ma) is None:
                    return ma

    def co_quyen_quan_ly(self):
        """Chỉ giảng viên và admin được sửa ngân hàng câu hỏi."""
        if self.nguoi_dung["quyen"] in ("giang_vien", "admin"):
            return True
        messagebox.showerror("Không có quyền", "Tài khoản này không được quản lý câu hỏi.")
        return False

    def them_mon(self):
        """Hỏi người dùng thông tin môn rồi thêm vào ngân hàng."""
        if not self.co_quyen_quan_ly():
            return
        ten = simpledialog.askstring("Thêm môn", "Tên môn:", parent=self)
        if ten is None:
            return
        mo_ta = simpledialog.askstring("Thêm môn", "Mô tả:", parent=self)
        if mo_ta is None:
            return
        try:
            ma = self.tao_ma("mon")
            self.bank.them_mon(Subject(ma, ten.strip(), mo_ta.strip()))
        except (ValueError, TypeError) as loi:
            messagebox.showerror("Lỗi", str(loi))
            return
        self.lam_moi_cay()
        self.trang_tao_de.cap_nhat_ngan_hang(self.bank)

    def them_chu_de(self):
        """Thêm chủ đề vào môn đang chọn."""
        if not self.co_quyen_quan_ly():
            return
        loai, ma_mon = self.muc_duoc_chon()
        if loai != "mon":
            if loai is not None:
                messagebox.showinfo("Thông báo", "Hãy chọn một môn học.")
            return
        ten = simpledialog.askstring("Thêm chủ đề", "Tên chủ đề:", parent=self)
        if ten is None:
            return
        try:
            ma = self.tao_ma("chu_de")
            self.bank.them_chu_de(Topic(ma, ma_mon, ten.strip()))
        except (ValueError, TypeError) as loi:
            messagebox.showerror("Lỗi", str(loi))
            return
        self.lam_moi_cay()
        self.trang_tao_de.cap_nhat_ngan_hang(self.bank)

    def sua_muc(self):
        """Sửa tên môn/chủ đề đang chọn."""
        if not self.co_quyen_quan_ly():
            return
        loai, ma = self.muc_duoc_chon()
        if loai == "mon":
            mon = self.bank.tim_mon(ma)
            ten = simpledialog.askstring("Sửa môn", "Tên môn:", initialvalue=mon.ten_mon, parent=self)
            if ten is None:
                return
            mo_ta = simpledialog.askstring("Sửa môn", "Mô tả:", initialvalue=mon.mo_ta, parent=self)
            if mo_ta is None:
                return
            try:
                self.bank.sua_mon(ma, ten, mo_ta)
            except ValueError as loi:
                messagebox.showerror("Lỗi", str(loi))
                return
        elif loai == "chu_de":
            chu_de = self.bank.tim_chu_de(ma)
            ten = simpledialog.askstring("Sửa chủ đề", "Tên chủ đề:",
                                        initialvalue=chu_de.ten_chu_de, parent=self)
            if ten is None:
                return
            try:
                self.bank.sua_chu_de(ma, ten_chu_de=ten)
            except ValueError as loi:
                messagebox.showerror("Lỗi", str(loi))
                return
        elif loai == "cau":
            self.mo_trinh_soan_cau_hoi(ma)
            return
        else:
            return
        self.lam_moi_cay()
        self.trang_tao_de.cap_nhat_ngan_hang(self.bank)

    def them_cau_hoi(self):
        """Mở màn hình thêm câu hỏi khi ngân hàng đã có chủ đề."""
        if not self.co_quyen_quan_ly():
            return
        if not any(mon.chu_de for mon in self.bank.subjects):
            messagebox.showinfo("Thông báo", "Hãy thêm chủ đề trước khi tạo câu hỏi.")
            return
        self.mo_trinh_soan_cau_hoi()

    def mo_trinh_soan_cau_hoi(self, ma_cau_hoi=None):
        """Mở trình soạn và cập nhật cây sau khi lưu câu hỏi."""
        cua_so = tk.Toplevel(self)
        cua_so.title("Soạn câu hỏi")
        cua_so.geometry("850x700")
        trinh_soan = QuestionEditor(cua_so, self.bank, self.lam_moi_cay)
        trinh_soan.pack(fill="both", expand=True)
        if ma_cau_hoi is not None:
            trinh_soan.nap_de_sua(ma_cau_hoi)

    def tao_danh_sach_de(self, trang):
        """Tạo bảng đề thi cho giảng viên hoặc sinh viên."""
        ttk.Label(trang, text="Danh sách đề kiểm tra",
                  font=("Arial", 12, "bold")).pack(anchor="w", padx=8, pady=8)
        self.bang_de = ttk.Treeview(trang, columns=("ma", "ten", "so_cau"),
                                    show="headings", height=12)
        for cot, nhan in (("ma", "Mã đề"), ("ten", "Tên đề"), ("so_cau", "Số câu")):
            self.bang_de.heading(cot, text=nhan)
            self.bang_de.column(cot, width=160 if cot != "ten" else 360)
        self.bang_de.pack(fill="both", expand=True, padx=8, pady=4)
        nut = ttk.Frame(trang)
        nut.pack(fill="x", padx=8, pady=8)
        ttk.Button(nut, text="Làm mới danh sách",
                   command=self.cap_nhat_danh_sach_de).pack(side="left", padx=3)
        if self.nguoi_dung["quyen"] == "sinh_vien":
            ttk.Button(nut, text="Làm bài đã chọn",
                       command=self.mo_bai_lam).pack(side="left", padx=3)
        else:
            ttk.Button(nut, text="Xuất đề TXT",
                       command=lambda: self.xuat_de(False)).pack(side="left", padx=3)
            ttk.Button(nut, text="Xuất đáp án TXT",
                       command=lambda: self.xuat_de(True)).pack(side="left", padx=3)

    def cap_nhat_danh_sach_de(self):
        """Hiển thị lại các đề đã được lưu trong ngân hàng."""
        for dong in self.bang_de.get_children():
            self.bang_de.delete(dong)
        for de in self.bank.exams:
            self.bang_de.insert("", "end", iid=de.id,
                               values=(de.id, de.ten_de, len(de.danh_sach_cau)))

    def de_duoc_chon(self):
        """Lấy đề đang chọn trên bảng."""
        chon = self.bang_de.selection()
        if not chon:
            messagebox.showinfo("Thông báo", "Hãy chọn một đề kiểm tra.")
            return None
        for de in self.bank.exams:
            if de.id == chon[0]:
                if not de.cac_cau:
                    return ExamGenerator(self.bank).tai_lap_de(de)
                return de
        messagebox.showerror("Lỗi", "Không tìm thấy đề kiểm tra.")
        return None

    def them_de_moi(self, de):
        """Lưu đề mới do form tạo đề gửi về."""
        if not self.co_quyen_quan_ly():
            return
        self.bank.exams.append(de)
        try:
            storage.save(self.bank, self.duong_dan)
        except (OSError, ValueError, TypeError) as loi:
            self.bank.exams.remove(de)
            messagebox.showerror("Lỗi lưu đề", str(loi))
            return
        self.cap_nhat_danh_sach_de()
        self.tabs.select(self.trang_de_da_tao)
        messagebox.showinfo("Thành công", "Đã tạo và lưu đề " + de.id)

    def xuat_de(self, co_dap_an):
        """Xuất đề hoặc đáp án thành file TXT riêng."""
        if not self.co_quyen_quan_ly():
            return
        try:
            de = self.de_duoc_chon()
            if de is None:
                return
            duong_dan = filedialog.asksaveasfilename(
                parent=self, defaultextension=".txt", filetypes=[("TXT", "*.txt")])
            if not duong_dan:
                return
            if co_dap_an:
                export_answer_key_txt(de, duong_dan)
            else:
                export_exam_txt(de, duong_dan)
        except (OSError, ValueError, KeyError) as loi:
            messagebox.showerror("Lỗi xuất đề", str(loi))
            return
        messagebox.showinfo("Thành công", "Đã xuất file " + duong_dan)

    def mo_bai_lam(self):
        """Mở đề đã chọn cho tài khoản sinh viên."""
        if self.nguoi_dung["quyen"] != "sinh_vien":
            return
        try:
            de = self.de_duoc_chon()
        except (ValueError, KeyError) as loi:
            messagebox.showerror("Không mở được đề", str(loi))
            return
        if de is None:
            return
        cua_so = tk.Toplevel(self)
        cua_so.title("Làm bài: " + de.ten_de)
        cua_so.geometry("900x700")
        form = AnswerEntryView(
            cua_so, de, self.nguoi_dung["ten"],
            lambda bai_lam: self.cham_bai(de, bai_lam, cua_so),
            cua_so.destroy,
        )
        form.pack(fill="both", expand=True)

    def cham_bai(self, de, bai_lam, cua_so):
        """Chấm, lưu kết quả và cập nhật biểu đồ."""
        if self.nguoi_dung["quyen"] != "sinh_vien":
            return
        try:
            ket_qua = GradingService().cham_diem(de, bai_lam, self.nguoi_dung["ten"])
            self.bank.results.append(ket_qua)
            try:
                storage.save(self.bank, self.duong_dan)
            except (OSError, ValueError, TypeError):
                self.bank.results.remove(ket_qua)
                raise
        except (OSError, ValueError, TypeError) as loi:
            messagebox.showerror("Không thể chấm bài", str(loi))
            return
        cua_so.destroy()
        self.cap_nhat_hien_thi_ket_qua()
        self.tabs.select(self.trang_ket_qua)
        messagebox.showinfo("Kết quả", "Bạn đạt " + str(ket_qua.diem) + " điểm.")

    def xoa_muc(self):
        """Xóa mục đã chọn sau khi xác nhận."""
        if not self.co_quyen_quan_ly():
            return
        loai, ma = self.muc_duoc_chon()
        if loai is None or not messagebox.askyesno("Xác nhận", "Xóa " + ma + "?"):
            return
        try:
            if loai == "mon":
                self.bank.xoa_mon(ma)
            elif loai == "chu_de":
                self.bank.xoa_chu_de(ma)
            else:
                self.bank.xoa_cau_hoi(ma)
        except (ValueError, KeyError) as loi:
            messagebox.showerror("Lỗi", str(loi))
            return
        self.lam_moi_cay()
        self.trang_tao_de.cap_nhat_ngan_hang(self.bank)
        self.chi_tiet.config(state="normal")
        self.chi_tiet.delete("1.0", "end")
        self.chi_tiet.config(state="disabled")

    def mo_file(self):
        """Đọc ngân hàng câu hỏi từ file JSON."""
        if not self.co_quyen_quan_ly():
            return
        duong_dan = filedialog.askopenfilename(parent=self, filetypes=[("JSON", "*.json")])
        if not duong_dan:
            return
        try:
            noi_dung = json.loads(Path(duong_dan).read_text(encoding="utf-8"))
            if not isinstance(noi_dung, dict):
                raise ValueError("File JSON phải chứa một đối tượng ngân hàng câu hỏi.")
            for ten in ("subjects", "topics", "questions"):
                if not isinstance(noi_dung.get(ten), list):
                    raise ValueError("File JSON cần có danh sách '" + ten + "'.")
            bank = storage.load(duong_dan)
            so_chu_de = sum(len(mon.chu_de) for mon in bank.subjects)
            if (len(bank.subjects) != len(noi_dung["subjects"])
                    or so_chu_de != len(noi_dung["topics"])
                    or len(bank._tat_ca_cau_hoi()) != len(noi_dung["questions"])):
                raise ValueError("Có chủ đề hoặc câu hỏi không thuộc môn/chủ đề nào.")
            loi_du_lieu = bank.kiem_tra_toan_bo()
            if loi_du_lieu:
                raise ValueError("\n".join(loi_du_lieu))
        except (OSError, UnicodeError, ValueError, KeyError, TypeError) as loi:
            messagebox.showerror("Lỗi mở file", str(loi))
            return
        self.bank = bank
        self.duong_dan = Path(duong_dan)
        self.trang_tao_de.cap_nhat_ngan_hang(bank)
        self.lam_moi_cay()
        self.cap_nhat_danh_sach_de()
        self.cap_nhat_hien_thi_ket_qua()

    def luu_file(self):
        """Lưu ngân hàng hiện tại vào file."""
        if not self.co_quyen_quan_ly():
            return
        if self.duong_dan is None:
            self.luu_file_moi()
            return
        try:
            storage.save(self.bank, self.duong_dan)
        except (OSError, ValueError, TypeError) as loi:
            messagebox.showerror("Lỗi lưu file", str(loi))
            return
        self.trang_thai.config(text="Đã lưu: " + str(self.duong_dan))

    def luu_file_moi(self):
        """Chọn tên file mới để lưu ngân hàng."""
        if not self.co_quyen_quan_ly():
            return
        duong_dan = filedialog.asksaveasfilename(parent=self, defaultextension=".json",
                                                  filetypes=[("JSON", "*.json")])
        if duong_dan:
            self.duong_dan = Path(duong_dan)
            self.luu_file()

    def cap_nhat_ket_qua(self, danh_sach):
        """Nhận danh sách Result từ phần chấm điểm để hiển thị."""
        if not self.co_quyen_quan_ly():
            return
        self.bank.results = danh_sach
        self.cap_nhat_hien_thi_ket_qua()

    def cap_nhat_hien_thi_ket_qua(self):
        """Sinh viên chỉ xem kết quả trùng tên tài khoản của mình."""
        if self.nguoi_dung["quyen"] == "sinh_vien":
            ket_qua_cua_toi = []
            for ket_qua in self.bank.results:
                if ket_qua.thi_sinh == self.nguoi_dung["ten"]:
                    ket_qua_cua_toi.append(ket_qua)
            self.trang_ket_qua.hien_ket_qua(ket_qua_cua_toi)
        else:
            self.trang_ket_qua.hien_ket_qua(self.bank.results)

    def doi_mat_khau(self):
        """Cho người đang đăng nhập đổi mật khẩu của mình."""
        mat_khau_cu = simpledialog.askstring("Đổi mật khẩu", "Mật khẩu hiện tại:",
                                             show="*", parent=self)
        if mat_khau_cu is None:
            return
        mat_khau_moi = simpledialog.askstring("Đổi mật khẩu", "Mật khẩu mới:",
                                              show="*", parent=self)
        if mat_khau_moi is None:
            return
        try:
            self.quan_ly_tai_khoan.doi_mat_khau(self.nguoi_dung["ten"],
                                                mat_khau_cu, mat_khau_moi)
        except ValueError as loi:
            messagebox.showerror("Không thể đổi mật khẩu", str(loi))
            return
        messagebox.showinfo("Thông báo", "Đổi mật khẩu thành công.")

    def thoat_tai_khoan(self):
        """Đóng màn hình hiện tại để trở lại đăng nhập."""
        self.dang_xuat = True
        self.destroy()

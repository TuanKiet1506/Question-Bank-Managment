# -*- coding: utf-8 -*-
"""Chấm bài và thống kê kết quả theo chủ đề, mức độ.

Điều chỉnh từ phần GradingService của Trương Hoài Bảo để dùng Result
và Exam đang được lưu trong JSON của dự án.
"""

from datetime import datetime
from uuid import uuid4

from src.models.entities import Result


class GradingService:
    """Chấm các loại câu hỏi dựa vào phương thức của từng lớp câu hỏi."""

    def cham_diem(self, exam, bai_lam, thi_sinh):
        """Trả về Result gồm điểm và chi tiết đúng/sai từng câu."""
        if not isinstance(bai_lam, dict):
            raise TypeError("Bài làm phải là danh sách câu trả lời theo mã câu hỏi.")
        if not thi_sinh:
            raise ValueError("Chưa có tên thí sinh.")
        if not exam.cac_cau:
            raise ValueError("Đề thi chưa có câu hỏi để chấm.")

        cac_ma = [cau.id for cau in exam.cac_cau]
        for ma in bai_lam:
            if ma not in cac_ma:
                raise ValueError("Câu hỏi " + str(ma) + " không thuộc đề thi.")

        chi_tiet = []
        tong_diem = 0.0
        for cau in exam.cac_cau:
            tra_loi = bai_lam.get(cau.id)
            if cau.LOAI == "multiple":
                if tra_loi is None:
                    tra_loi = []
                if not isinstance(tra_loi, (list, tuple, set)):
                    raise TypeError("Câu " + cau.id + " cần chọn nhiều phương án.")
            elif tra_loi is not None and not isinstance(tra_loi, str):
                raise TypeError("Câu " + cau.id + " cần câu trả lời dạng chữ.")

            diem_cau = cau.cham(tra_loi)
            dung = diem_cau > 0
            tong_diem += diem_cau
            chi_tiet.append({
                "question_id": cau.id,
                "topic_id": cau.topic_id,
                "muc_do": cau.muc_do,
                "dung": dung,
                "diem": diem_cau,
            })

        return Result(
            id="R" + uuid4().hex[:10],
            exam_id=exam.id,
            thi_sinh=thi_sinh,
            diem=tong_diem,
            chi_tiet=chi_tiet,
            thoi_gian=datetime.now().strftime("%d/%m/%Y %H:%M"),
        )

    def _thong_ke(self, result, ten_truong):
        """Đếm câu đúng/sai theo một trường trong chi tiết bài làm."""
        thong_ke = {}
        for dong in result.chi_tiet:
            nhom = dong.get(ten_truong)
            if not nhom:
                continue
            if nhom not in thong_ke:
                thong_ke[nhom] = {"tong": 0, "dung": 0, "sai": 0}
            thong_ke[nhom]["tong"] += 1
            if dong.get("dung"):
                thong_ke[nhom]["dung"] += 1
            else:
                thong_ke[nhom]["sai"] += 1
        for so_lieu in thong_ke.values():
            so_lieu["ty_le_dung"] = 100 * so_lieu["dung"] / so_lieu["tong"]
        return thong_ke

    def thong_ke_theo_chu_de(self, result):
        """Thống kê số câu đúng/sai và tỷ lệ đúng theo chủ đề."""
        return self._thong_ke(result, "topic_id")

    def thong_ke_theo_muc_do(self, result):
        """Thống kê số câu đúng/sai và tỷ lệ đúng theo mức độ."""
        return self._thong_ke(result, "muc_do")

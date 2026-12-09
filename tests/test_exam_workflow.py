# -*- coding: utf-8 -*-
"""Kiểm tra tạo đề, chấm bài và lưu/mở lại dữ liệu."""

import tempfile
import unittest
from pathlib import Path

from src.services.exam_export import export_answer_key_txt, export_exam_txt
from src.services.exam_generator import ExamGenerator
from src.services.grading import GradingService
from src.utils import storage
from tests.test_exam_generator import build_bank


class ExamWorkflowTests(unittest.TestCase):
    def test_tao_de_cham_bai_va_mo_lai(self):
        bank = build_bank()
        matrix = [
            {"topic_id": "T01", "muc_do": "De", "so_cau": 3},
            {"topic_id": "T01", "muc_do": "TrungBinh", "so_cau": 2},
        ]
        exam = ExamGenerator(bank).sinh_de(matrix, seed=12, ma_de="E12")
        bank.exams.append(exam)

        bai_lam = {}
        for cau in exam.cac_cau:
            if cau.LOAI == "multiple":
                bai_lam[cau.id] = [pa.id for pa in cau.dap_an_dung()]
            elif cau.LOAI == "fill":
                bai_lam[cau.id] = cau.dap_an_dung()[0].noi_dung
            else:
                bai_lam[cau.id] = cau.dap_an_dung()[0].id
        result = GradingService().cham_diem(exam, bai_lam, "sinhvien")
        bank.results.append(result)

        self.assertEqual(result.diem, 5.0)
        self.assertEqual(result.thong_ke_chu_de()["T01"]["so_dung"], 5)
        self.assertEqual(GradingService().thong_ke_theo_muc_do(result)["De"]["dung"], 3)

        # Sửa ngân hàng sau khi tạo đề không được thay đổi đề đã lưu.
        bank.tim_cau_hoi(exam.cac_cau[0].id).noi_dung = "Nội dung mới"
        self.assertNotEqual(exam.cac_cau[0].noi_dung, "Nội dung mới")

        with tempfile.TemporaryDirectory() as thu_muc:
            path = Path(thu_muc) / "bank.json"
            storage.save(bank, path)
            da_mo = storage.load(path)
            self.assertEqual(da_mo.exams[0].to_dict(), exam.to_dict())
            self.assertEqual(da_mo.results[0].diem, 5.0)

            path_de = Path(thu_muc) / "de.txt"
            path_dap_an = Path(thu_muc) / "dap_an.txt"
            export_exam_txt(da_mo.exams[0], path_de)
            export_answer_key_txt(da_mo.exams[0], path_dap_an)
            self.assertNotIn("Đáp án", path_de.read_text(encoding="utf-8"))
            self.assertIn("ĐÁP ÁN", path_dap_an.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

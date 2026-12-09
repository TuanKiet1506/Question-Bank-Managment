# -*- coding: utf-8 -*-
"""Xuất đề và đáp án từ phần Trương Hoài Bảo."""

import json
from pathlib import Path


def _danh_sach_phuong_an(exam, cau):
    """Trả về phương án theo đúng thứ tự đã trộn của đề."""
    thu_tu = exam.thu_tu_phuong_an.get(cau.id, [])
    return sorted(
        cau.options,
        key=lambda pa: thu_tu.index(pa.id) if pa.id in thu_tu else len(thu_tu),
    )


def export_exam_txt(exam, duong_dan):
    path = Path(duong_dan)
    path.parent.mkdir(parents=True, exist_ok=True)
    dong = [
        exam.ten_de,
        f"Mã đề: {exam.id}",
        f"Seed: {exam.seed}",
        f"Số câu: {len(exam.cac_cau)}",
        f"Tổng điểm: {sum(cau.diem for cau in exam.cac_cau):g}",
        "",
    ]
    for index, cau in enumerate(exam.cac_cau, start=1):
        dong.append(f"Câu {index}. {cau.noi_dung}")
        if cau.LOAI == "fill":
            dong.append("   Trả lời: ______________________________")
        else:
            for option_index, option in enumerate(_danh_sach_phuong_an(exam, cau)):
                ky_tu = chr(ord("A") + option_index)
                dong.append(f"   {ky_tu}. {option.noi_dung}")
        dong.append("")
    path.write_text("\n".join(dong), encoding="utf-8")
    return path


def export_answer_key_txt(exam, duong_dan):
    path = Path(duong_dan)
    path.parent.mkdir(parents=True, exist_ok=True)
    dong = [f"ĐÁP ÁN - {exam.ten_de}", f"Mã đề: {exam.id}", ""]
    for index, cau in enumerate(exam.cac_cau, start=1):
        if cau.LOAI == "fill":
            dap_an = "; ".join(
                option.noi_dung
                for option in cau.dap_an_dung()
            )
        else:
            ky_tu_theo_id = {
                pa.id: chr(ord("A") + vi_tri)
                for vi_tri, pa in enumerate(_danh_sach_phuong_an(exam, cau))
            }
            dap_an = ", ".join(
                f"{ky_tu_theo_id[option.id]} ({option.noi_dung})"
                for option in cau.dap_an_dung()
            )
        dong.append(f"Câu {index}: {dap_an}")
    path.write_text("\n".join(dong) + "\n", encoding="utf-8")
    return path


def save_exam_json(exam, duong_dan):
    path = Path(duong_dan)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(exam.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path

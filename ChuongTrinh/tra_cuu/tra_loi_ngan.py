"""Câu trả lời ngắn: tìm câu hỏi mẫu giống câu người dùng nhất và lấy đáp án của câu đó.

Độ giống = độ giống chuỗi (không dấu). Chỉ trả lời khi độ giống >= NGUONG để tránh trả lời sai ý.
"""
from difflib import SequenceMatcher

from .xu_ly_cau import bo_dau, chu_thuong, chuan_hoa_cau

NGUONG = 0.72


def tra_loi_ngan(cau_hoi: str, kho, nguong: float = NGUONG):
    q = bo_dau(chu_thuong(chuan_hoa_cau(cau_hoi, kho.tu_vung)[0]))
    tot, chon = 0.0, None
    for c in kho.cau_hoi:
        r = SequenceMatcher(None, q, bo_dau(chu_thuong(c['cau_hoi']))).ratio()
        if r > tot:
            tot, chon = r, c
    if chon is None or tot < nguong:
        return None
    return {**chon, 'do_giong': tot}

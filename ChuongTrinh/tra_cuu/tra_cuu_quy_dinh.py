"""Bài toán 1 – Tra cứu quy định theo số Điều (Khoản) hoặc theo từ khóa."""
import re

from .xu_ly_cau import bo_dau, chu_thuong, tach_tu, _tim_cum

from difflib import SequenceMatcher


def _giong(a: str, b: str, nguong: float = 0.75) -> bool:
    return a == b or SequenceMatcher(None, a, b).ratio() >= nguong


def tim_so_dieu(cau: str):
    """'Khoản 4 Điều 12 quy định gì' -> ('12', '4');  'Điều 22' -> ('22', None);  không có -> None

    Chấp nhận gõ sai chữ "Điều"/"Khoản" (ví dụ "Điề 23", "Khoả 4") nếu ngay sau nó là một con số.
    """
    tu = bo_dau(chu_thuong(cau)).split()
    dieu = khoan = None
    for i in range(len(tu) - 1):
        so = tu[i + 1]
        if not re.fullmatch(r'\d+[a-z]?', so):
            continue
        if dieu is None and _giong(tu[i], 'dieu'):
            dieu = so
        elif khoan is None and _giong(tu[i], 'khoan'):
            khoan = so
    return (dieu, khoan) if dieu else None


def tra_theo_dieu(cau: str, kho) -> list[str]:
    """Trả về danh sách mã Khoản của Điều (Khoản) được nhắc tới trong câu."""
    kq = tim_so_dieu(cau)
    if not kq:
        return []
    dieu, khoan = kq
    if khoan and f'{dieu}.{khoan}' in kho.van_ban:
        return [f'{dieu}.{khoan}']
    return kho.khoan_cua_dieu(dieu)


def tra_theo_tu_khoa(tu: str, kho) -> list[str]:
    """Tìm các Khoản chứa đúng cụm từ (giống Ctrl+F, có hỗ trợ gõ không dấu)."""
    cum = tach_tu(tu)
    cum_kd = [bo_dau(t) for t in cum]
    kq = []
    for ma, k in kho.van_ban.items():
        if k['bai_bo']:
            continue
        chu = tach_tu(f"{k['ten_dieu']} {k['noi_dung']}")
        if _tim_cum(cum, chu) >= 0 or _tim_cum(cum_kd, [bo_dau(t) for t in chu]) >= 0:
            kq.append(ma)
    return kq

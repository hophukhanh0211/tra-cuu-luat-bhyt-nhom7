"""Cách tìm kiếm thông thường (kiểu Ctrl+F) – CHỈ DÙNG ĐỂ SO SÁNH với hệ thống của nhóm.

Không dùng từ điển cách nói khác, không dùng mạng ngữ nghĩa, không sửa chính tả:
mỗi Khoản được chấm bằng số chữ (âm tiết) của câu hỏi có xuất hiện trong Khoản đó.
Để so sánh công bằng, câu hỏi thẳng số Điều vẫn được tra theo số Điều như hệ thống của nhóm.
"""
from .tra_cuu_quy_dinh import tra_theo_dieu
from .xu_ly_cau import tach_tu

# Những chữ quá phổ biến, không mang nghĩa tìm kiếm
TU_DUNG = set('có không được là của và thì cho với các những một này đó khi nào gì bao nhiêu thế như '
              'làm sao ai tôi mình bạn phải bị ở đâu về theo trong nếu hay hoặc lại đã đang sẽ rồi '
              'mấy vậy ạ nhé hả à ơi bảo hiểm y tế'.split())


def tra_cuu(cau_hoi: str, kho, so_ket_qua: int = 3) -> list[str]:
    theo_dieu = tra_theo_dieu(cau_hoi, kho)
    if theo_dieu:
        return theo_dieu
    tu_hoi = {t for t in tach_tu(cau_hoi) if t not in TU_DUNG}
    if not tu_hoi:
        return []
    diem = {}
    for ma, k in kho.van_ban.items():
        if k['bai_bo']:
            continue
        chu = set(tach_tu(f"{k['ten_dieu']} {k['noi_dung']}"))
        d = len(tu_hoi & chu)
        if d:
            diem[ma] = d
    return sorted(diem, key=lambda m: -diem[m])[:so_ket_qua]

"""Khung câu hỏi (frame) – tách CÁCH HỎI khỏi NỘI DUNG HỎI.

Ý tưởng (Minsky 1975, "A Framework for Representing Knowledge"): một câu hỏi là một khung có
chỗ trống. Ví dụ "[X] có được bảo hiểm trả không?" – phần "có được bảo hiểm trả không" là KHUNG,
chỉ cho biết người hỏi muốn biết chuyện chi trả; phần X ("tiêm botox") mới là NỘI DUNG.

Mỗi khung gồm:
  - mẫu chữ nhận diện khung (viết không dấu, chịu được câu gõ không dấu);
  - các Điều ứng viên: lấy theo TÊN ĐIỀU trong Luật, không lấy từ câu hỏi bị sai
    (ví dụ khung "hỏi mức hưởng" -> Điều 22 "Mức hưởng bảo hiểm y tế ...").

Cách dùng trong tra_cuu_ngu_nghia.py:
  1. Từ khóa nằm gọn TRONG phần khung bị giảm mức kích hoạt (HE_SO_TU_KHUNG): "có được bảo hiểm
     trả" không còn là bằng chứng cho Điều 21.
  2. Khoản thuộc Điều ứng viên của khung được cộng HE_SO_KHUNG.
  3. Ngoại lệ thắng quy định chung (chiến lược "specificity" khi giải quyết xung đột luật trong hệ
     chuyên gia – McDermott & Forgy 1978; trong luật học: quy định riêng/ngoại lệ được áp dụng
     trước quy định chung): với khung hỏi chi trả, NẾU phần nội dung kích hoạt một từ khóa thuộc
     Điều 23 "Các trường hợp không được hưởng" THÌ các Khoản đó được cộng HE_SO_NGOAI_LE.
"""
import re

from .xu_ly_cau import bo_dau, chu_thuong, tach_tu

_BH = r'(bao hiem( y te)?|bhyt|quy( bao hiem y te)?)'

# (tên khung, mẫu nhận diện, mẫu bắt buộc khác trong câu hoặc None, các Điều ứng viên, tên Điều làm nguồn)
KHUNG = [
    ('hỏi có được chi trả',
     rf'\b(co )?duoc {_BH} (chi tra|tra( tien)?|thanh toan|chi)( tien)?( khong)?\b'
     rf'|\b{_BH} co (chi tra|tra|thanh toan)( tien)?( khong)?\b'
     rf'|\bco duoc (huong )?({_BH} )?(chi tra|thanh toan|tra tien|tra|huong)( {_BH})?( khong)?\b'
     rf'|\b(co )?(dung|xai|su dung) (duoc )?the( {_BH})? (duoc )?(khong)?\b'
     # thêm sau test 3: "có được BHYT không", "có được hưởng bảo hiểm không"
     rf'|\bco duoc (huong )?{_BH}( khong)?\b',
     None, ('21', '22', '23'), 'Điều 21 Phạm vi được hưởng / 22 Mức hưởng / 23 Các trường hợp không được hưởng'),
    ('hỏi mức hưởng',
     rf'\bhuong( {_BH})? (bao nhieu|muc nao|theo muc nao|may phan tram|bao nhieu phan tram|theo (dien|quyen loi) nao)\b'
     rf'|\b(duoc )?({_BH} )?(tra|chi tra|thanh toan) (bao nhieu|may phan tram|muc nao)\b|\bmuc huong\b',
     None, ('22',), 'Điều 22 Mức hưởng bảo hiểm y tế'),
    ('hỏi mức đóng',
     r'\bdong (bao nhieu|muc nao|het bao nhieu)\b|\bmuc dong\b|\b(het|ton|mat) bao nhieu( tien)?\b'
     r'|\btien (mua|dong) (tinh )?(sao|the nao|bao nhieu)\b',
     None, ('13',), 'Điều 13 Mức đóng và trách nhiệm đóng'),
    ('hỏi căn cứ đóng',
     r'\b(dua (tren|vao)|can cu( vao)?|tinh theo|theo)\b( nhung)?( cac)? (khoan )?(luong|tien cong|khoan tien|tro cap)'
     r'( nao| gi)?\b',
     r'\bdong\b', ('14',), 'Điều 14 Tiền lương, tiền công, tiền trợ cấp làm căn cứ đóng'),
    ('hỏi phương thức đóng',
     r'\b(theo|moi) (thang|quy|nam|6 thang|sau thang)\b.{0,15}\bhay\b|\b(theo )?ky nao\b|\bbao lau (dong )?mot lan\b',
     r'\b(dong|nop|chuyen tien)\b', ('15',), 'Điều 15 Phương thức đóng'),
    ('hỏi giá trị thẻ',
     r'\b(co )?gia tri (su dung )?(tu |den |toi )?(khi nao|bao lau|luc nao)\b'
     r'|\bcon (dung|xai|su dung) (duoc )?(den |toi )?(khi nao|bao lau|nua|duoc)\b|\bcon (gia tri|han)\b',
     r'\bthe\b', ('16',), 'Điều 16 Thẻ bảo hiểm y tế'),
]
_KHUNG = [(ten, re.compile(m), re.compile(b) if b else None, dieu) for ten, m, b, dieu, _n in KHUNG]
DIEU_NGOAI_LE = '23'          # Điều 23 "Các trường hợp không được hưởng bảo hiểm y tế"
KHUNG_CO_NGOAI_LE = {'hỏi có được chi trả', 'hỏi mức hưởng'}


def nhan_dien(cau_hoi: str) -> list[dict]:
    """-> [{'ten', 'dieu': (...), 'tu': chữ đầu, 'den': chữ cuối + 1}] (vị trí tính theo tach_tu)."""
    chu = [bo_dau(chu_thuong(t)) for t in tach_tu(cau_hoi)]
    s = ' '.join(chu)
    ra = []
    for ten, mau, bat_buoc, dieu in _KHUNG:
        if bat_buoc is not None and not bat_buoc.search(s):
            continue
        m = mau.search(s)
        if not m:
            continue
        tu = s[:m.start()].count(' ')
        den = tu + len(m.group(0).strip().split())
        ra.append({'ten': ten, 'dieu': dieu, 'tu': tu, 'den': den})
    return ra


def trong_khung(tu: int, den: int, khung: list[dict]) -> bool:
    """Đoạn chữ [tu, den) có nằm gọn trong phần khung nào không."""
    return any(k['tu'] <= tu and den <= k['den'] for k in khung)

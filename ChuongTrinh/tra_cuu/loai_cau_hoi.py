"""Phân loại câu hỏi theo KIỂU CÂU TRẢ LỜI (answer-type classification).

Ý tưởng (Li & Roth 2002, "Learning Question Classifiers"; Moldovan và cộng sự 2000): hệ hỏi đáp
nên biết câu hỏi cần LOẠI thông tin gì (một con số %, một khoảng thời gian, một cơ quan, một định
nghĩa...) rồi ưu tiên đoạn văn có chứa loại thông tin đó.

Ở đây dùng luật NẾU–THÌ trên mẫu chữ (không dấu, chịu được gõ không dấu):
    NẾU câu hỏi có mẫu "do ai quy định"  THÌ ưu tiên Khoản có "Chính phủ/Bộ trưởng ... quy định"
    NẾU câu hỏi có mẫu "bao lâu"         THÌ ưu tiên Khoản có số ngày / "thời hạn"
    ...
Các mẫu viết theo NGỮ PHÁP CHUNG của câu hỏi tiếng Việt, không theo từng câu hỏi cụ thể.
Chỉ dùng để XẾP LẠI các Khoản đã có điểm (không tự thêm Khoản mới).
"""
import re

from .xu_ly_cau import bo_dau, chu_thuong

# (tên, mẫu trong câu hỏi, mẫu trong Khoản) – viết không dấu
LOAI = [
    ('hỏi cơ quan quy định',
     r'\b(ai|co quan nao|bo nao|cap nao|ben nao)\b.{0,25}\b(quy dinh|ban hanh|huong dan|quyet dinh|to chuc)\b'
     r'|\b(do|boi)\s+(ai|co quan nao|bo nao)\b',
     r'\b(chinh phu|bo truong|bo y te|bo tai chinh|bao hiem xa hoi viet nam|uy ban nhan dan|kiem toan nha nuoc)'
     r'\b.{0,40}\b(quy dinh|ban hanh|quyet dinh|huong dan|thuc hien)\b|\bquy dinh chi tiet\b'),
    ('hỏi thời hạn',
     r'\b(bao lau|may ngay|bao nhieu ngay|thoi han|han chot|cham nhat|trong vong|mat may)\b',
     r'\b\d+\s*ngay\b|\bthoi han\b|\bngay lam viec\b|\bcham nhat\b|\bhang (thang|quy|nam)\b|\bdinh ky\b'),
    ('hỏi tỷ lệ phần trăm',
     r'\b(phan tram|bao nhieu phan|may phan|ty le)\b|%',
     r'\d+(,\d+)?\s*%'),
    ('hỏi định nghĩa',
     r'\b(la gi|goi la gi|the nao la|duoc hieu|nghia la gi|la hanh vi gi|khai niem)\b',
     r'^\W*(\d+[a-z]?\.\s*)?[^,.;:]{3,80}\bla (hinh thuc|viec|hanh vi|quy|co so|van ban|tranh chap|hoat dong|'
     r'nhung|muc|cac)\b'),
    ('hỏi giấy tờ, hồ sơ',
     r'\b(giay to|ho so|can mang|mang theo|mang gi|thu tuc|to khai|lam don)\b',
     r'\b(ho so|don de nghi|giay to|to khai|xuat trinh|danh sach)\b'),
    ('hỏi số tiền đóng',
     r'\b(bao nhieu tien|dong bao nhieu|muc dong|het bao nhieu|ton bao nhieu|gia bao nhieu)\b',
     r'\b(muc dong|muc tham chieu)\b|\d+\s*%'),
]
_LOAI = [(ten, re.compile(q), re.compile(a)) for ten, q, a in LOAI]
_KHOP_KHOAN = {}


def _khong_dau(s: str) -> str:
    return bo_dau(chu_thuong(s))


def loai_cua(cau_hoi: str) -> list[str]:
    """Các kiểu câu trả lời mà câu hỏi cần."""
    s = _khong_dau(cau_hoi)
    return [ten for ten, q, _a in _LOAI if q.search(s)]


def khoan_phu_hop(ma: str, khoan: dict, ten_loai: str) -> bool:
    """Khoản có chứa loại thông tin mà câu hỏi cần không."""
    key = (ma, ten_loai)
    if key not in _KHOP_KHOAN:
        a = next(a for ten, _q, a in _LOAI if ten == ten_loai)
        _KHOP_KHOAN[key] = bool(a.search(_khong_dau(khoan['noi_dung'])))
    return _KHOP_KHOAN[key]

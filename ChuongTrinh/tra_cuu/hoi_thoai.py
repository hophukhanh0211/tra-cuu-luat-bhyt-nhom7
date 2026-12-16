"""Các tiện ích hội thoại cho trang web:
  - doc_so_tien      : đọc số tiền trong câu ("10 triệu", "500k", "2.000.000đ") để tính tiền cụ thể
  - tinh_tien        : chi phí × tỷ lệ quỹ BHYT trả -> BHYT trả / người bệnh tự trả
  - them_ngu_canh    : câu hỏi tiếp theo ("Thế đóng bao nhiêu?") mượn đối tượng của câu trước
  - mo_ho            : hai Khoản đứng đầu gần bằng điểm và thuộc hai Điều khác nhau -> nên hỏi lại
  - doc_duoc         : câu có phải tiếng Việt đọc được không (để từ chối lịch sự câu gõ bừa)
  - loai_bao_hiem_khac: câu hỏi về loại bảo hiểm khác (xe máy, nhân thọ…)
"""
import re

from .xu_ly_cau import VIET_TAT, bo_dau, chuan_hoa_cau, khop, tach_tu

# ---------------- Số tiền ----------------
_DON_VI = {'tỷ': 1e9, 'ty': 1e9, 'tỉ': 1e9, 'triệu': 1e6, 'trieu': 1e6, 'tr': 1e6, 'củ': 1e6, 'cu': 1e6,
           'nghìn': 1e3, 'nghin': 1e3, 'ngàn': 1e3, 'ngan': 1e3, 'k': 1e3, 'đồng': 1, 'dong': 1, 'đ': 1, 'vnd': 1}
_MAU_TIEN = re.compile(r'(\d+(?:[.,]\d+)*)\s*(' + '|'.join(sorted(_DON_VI, key=len, reverse=True)) + r')?(?![\wà-ỹ])',
                       re.IGNORECASE)


def doc_so_tien(cau: str):
    """-> số tiền (đồng) lớn nhất nhắc tới trong câu, hoặc None. Số không có đơn vị phải ≥ 10.000."""
    ket_qua = None
    for so, dv in _MAU_TIEN.findall(cau.lower()):
        if dv:
            so = so.replace('.', '').replace(',', '.') if dv.lower() in ('đồng', 'dong', 'đ', 'vnd') \
                else so.replace(',', '.')
            if so.count('.') > 1:
                so = so.replace('.', '')
            gia = float(so) * _DON_VI[dv.lower()]
        else:
            gia = float(so.replace('.', '').replace(',', ''))
            if gia < 10000:
                continue
        ket_qua = max(ket_qua or 0, gia)
    return ket_qua


def _phan_tram(s: str) -> list[float]:
    return [float(x.replace(',', '.')) for x in re.findall(r'(\d+(?:[.,]\d+)?)\s*%', str(s))]


def tinh_tien(chi_phi: float, ty_le: str):
    """-> (BHYT trả thấp nhất, BHYT trả cao nhất) theo đồng; ty_le có thể là "64%" hoặc "từ 50% đến 100%"."""
    p = _phan_tram(ty_le)
    if not p:
        return None
    return chi_phi * min(p) / 100, chi_phi * max(p) / 100


def dinh_dang_tien(so: float) -> str:
    return f'{so:,.0f}'.replace(',', '.') + ' đ'


# ---------------- Ngữ cảnh (câu hỏi tiếp theo) ----------------
DAU_HIEU_HOI_TIEP = ('thế', 'vậy', 'còn', 'thì sao', 'trường hợp đó', 'người đó', 'họ', 'em ấy', 'cái đó', 'như vậy',
                     'trường hợp này', 'nếu vậy')


def them_ngu_canh(cau: str, su_kien_cau: dict, ngu_canh: dict):
    """ngu_canh: sự kiện của câu trước {thuộc tính: giá trị}. Câu mới không nói đối tượng mà trông giống
    câu hỏi tiếp theo (có "thế/vậy/còn…" hoặc rất ngắn) thì mượn đối tượng của câu trước.
    -> (câu dùng để tra, đối tượng mượn hoặc None)"""
    if not ngu_canh or 'doi_tuong' in su_kien_cau or 'doi_tuong' not in ngu_canh:
        return cau, None
    tu = tach_tu(cau)
    c = ' ' + ' '.join(tu) + ' '
    kd = ' ' + bo_dau(' '.join(tu)) + ' '
    khong_dau = c == kd          # chỉ so không dấu khi người dùng gõ không dấu ("thẻ" ≠ "thế")
    tiep = len(tu) <= 6 or any(f' {d} ' in c or (khong_dau and f' {bo_dau(d)} ' in kd) for d in DAU_HIEU_HOI_TIEP)
    if not tiep:
        return cau, None
    doi_tuong = ngu_canh['doi_tuong']
    return f'{cau} – đối với {doi_tuong}', doi_tuong


# ---------------- Câu mơ hồ ----------------
NGUONG_MO_HO = 0.9   # điểm Khoản thứ 2 ≥ 90% Khoản thứ 1 (khảo sát trên 313 câu: hỏi lại ~12% số câu)


def mo_ho(kq: dict, kho):
    """-> [mã Khoản 1, mã Khoản 2] nếu nên hỏi lại người dùng, ngược lại None."""
    r = kq.get('ket_qua', [])
    if len(r) < 2 or not r[0].get('diem') or kq.get('theo_dieu'):
        return None
    if r[1]['diem'] / r[0]['diem'] < NGUONG_MO_HO:
        return None
    if kho.van_ban[r[0]['ma']]['dieu'] == kho.van_ban[r[1]['ma']]['dieu']:
        return None
    return [r[0]['ma'], r[1]['ma']]


# ---------------- Câu đọc được hay không ----------------
_AM_TIET = re.compile(r'^(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdghklmnpqrstvx])?'
                      r'[aeiouy]{1,3}(ng|nh|ch|[cmnpt])?$')


def doc_duoc(cau: str, tu_vung=None) -> bool:
    """Ít nhất một nửa số chữ phải là âm tiết tiếng Việt (hoặc chữ viết tắt / số / từ có trong luật)."""
    chuan = chuan_hoa_cau(cau, tu_vung)[0]
    tu = [t for t in tach_tu(chuan) if not t.isdigit()]
    if not tu:
        return False
    hop = sum(1 for t in tu if _AM_TIET.match(bo_dau(t).replace('đ', 'd')) or t in VIET_TAT
              or (tu_vung and t in tu_vung))
    return hop / len(tu) >= 0.5


def loai_bao_hiem_khac(cau: str):
    """-> tên loại bảo hiểm khác nếu câu hỏi về nó (bảo hiểm xe máy, nhân thọ…), ngược lại None."""
    from .tra_cuu_ngu_nghia import BAO_HIEM_KHAC
    tu = tach_tu(chuan_hoa_cau(cau)[0])
    kd = [bo_dau(t) for t in tu]
    for w in sorted(BAO_HIEM_KHAC, key=len, reverse=True):
        if khop(w, tu, kd):
            return w
    return None


def tach_cau_hoi(van_ban: str) -> list[str]:
    """Tách một ô nhập có nhiều câu hỏi thành từng câu.

    Chỉ tách ở dấu "?", dấu ";" và chỗ xuống dòng. Không tách ở dấu chấm, vì câu hỏi thật hay có
    câu kể bối cảnh trước ("Em đi làm ở tỉnh khác. Khám ở đó có được hưởng không?").
    Đoạn quá ngắn (dưới 3 chữ) được ghép vào câu trước.
    """
    ra = []
    for doan in re.split(r'(?<=\?)|[;\n]+', van_ban):
        doan = re.sub(r'^\s*(\d+[.)]|[-•*])\s*', '', doan or '').strip()
        if not doan:
            continue
        if ra and len(doan.split()) < 3:
            ra[-1] = f'{ra[-1]} {doan}'
        else:
            ra.append(doan)
    return ra or [van_ban.strip()]


# Tỷ lệ đóng đang áp dụng: Luật chỉ ghi "tối đa 6%"; mức cụ thể 4,5% do Chính phủ quy định
# (Nghị định 146/2018/NĐ-CP, Điều 7). Mức tham chiếu = lương cơ sở 2.340.000 đ (Nghị định 73/2024/NĐ-CP).
TY_LE_DONG = 0.045
LUONG_CO_SO = 2_340_000


def tinh_muc_dong(nhom: str, luong) -> list[str]:
    """-> các dòng giải thích số tiền phải đóng mỗi tháng theo nhóm tham gia (rỗng nếu không tính được)."""
    nhom = nhom or ''
    if 'cùng đóng' in nhom and luong:
        tong = luong * TY_LE_DONG
        return [f'Bạn (người lao động) đóng 1/3 = 1,5% lương = **{dinh_dang_tien(tong / 3)}/tháng** (trừ vào lương)',
                f'Tổng tiền BHYT mỗi tháng: 4,5% × {dinh_dang_tien(luong)} = **{dinh_dang_tien(tong)}**',
                f'Công ty đóng 2/3 = 3% lương = **{dinh_dang_tien(tong * 2 / 3)}/tháng**',
                f'Theo Luật, mức đóng không vượt quá 6% lương (= {dinh_dang_tien(luong * 0.06)}/tháng).']
    if 'tự đóng' in nhom:
        mot = LUONG_CO_SO * TY_LE_DONG
        return [f'Người thứ nhất: 4,5% × lương cơ sở {dinh_dang_tien(LUONG_CO_SO)} = **{dinh_dang_tien(mot)}/tháng** '
                f'(**{dinh_dang_tien(mot * 12)}/năm**)',
                'Nếu đóng theo hộ gia đình: người thứ 2, 3, 4 đóng 70%, 60%, 50% mức người thứ nhất; từ người thứ 5 đóng 40% (Điều 13.6).']
    if 'hỗ trợ' in nhom:
        mot = LUONG_CO_SO * TY_LE_DONG
        return [f'Mức đóng đủ: 4,5% × lương cơ sở {dinh_dang_tien(LUONG_CO_SO)} = {dinh_dang_tien(mot)}/tháng; '
                'Nhà nước hỗ trợ một phần (Điều 13.3 điểm d), bạn chỉ đóng phần còn lại.']
    return []

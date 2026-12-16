"""Suy diễn tiến trên hệ luật dẫn NẾU–THÌ (file neu_thi.xlsx).

Các bước:
  1. Rút sự kiện ban đầu từ câu hỏi (sheet su_kien), ví dụ "sinh viên" -> doi_tuong = học sinh, sinh viên
  2. Lặp: duyệt các luật theo thứ tự; luật nào có đủ giả thiết và kết luận chưa biết thì áp dụng,
     thêm kết luận vào tập sự kiện. Dừng khi một vòng không sinh thêm sự kiện mới.
  3. Giải quyết xung đột: một thuộc tính đã có giá trị thì luật sau không ghi đè (luật trước được ưu tiên).
Kết quả gồm tập sự kiện cuối cùng và chuỗi luật đã dùng (để giải thích).
"""
import re

from .xu_ly_cau import bo_dau, chuan_hoa_cau, khop, tach_tu


def _tach_menh_de(s: str) -> tuple[str, str]:
    a, _, b = s.partition('=')
    return a.strip(), b.strip()


def _gia_thiet(neu: str) -> list[tuple[str, str]]:
    return [_tach_menh_de(p) for p in re.split(r'\s+VÀ\s+', neu)]


def _phan_tram(s: str):
    m = re.fullmatch(r'\s*(\d+(?:[.,]\d+)?)\s*%\s*', s)
    return float(m.group(1).replace(',', '.')) if m else None


def gia_tri_ket_luan(gia_tri: str, biet: dict) -> str:
    """Giá trị kết luận của luật; "a × b" là phép nhân hai tỷ lệ phần trăm đã biết."""
    if '×' not in gia_tri:
        return gia_tri
    a, b = [x.strip() for x in gia_tri.split('×')]
    pa, pb = _cac_phan_tram(biet[a]), _cac_phan_tram(biet[b])
    if not pa or not pb:
        return f'{biet[a]} × {biet[b]}'
    thap, cao = min(pa) * min(pb) / 100, max(pa) * max(pb) / 100
    return f'{thap:g}%' if thap == cao else f'từ {thap:g}% đến {cao:g}%'


def _cac_phan_tram(s: str) -> list[float]:
    """"64%" -> [64];  "từ 50% đến 100% (Chính phủ quy định)" -> [50, 100]"""
    return [float(x.replace(',', '.')) for x in re.findall(r'(\d+(?:[.,]\d+)?)\s*%', str(s))]


def rut_su_kien(cau_hoi: str, kho) -> dict:
    """Sự kiện ban đầu rút từ câu hỏi: {thuộc tính: (giá trị, cụm từ đã khớp)}"""
    tu = tach_tu(chuan_hoa_cau(cau_hoi, kho.tu_vung)[0])
    kd = [bo_dau(t) for t in tu]
    su_kien = {}
    for cum_tu, sk in kho.su_kien:
        thuoc_tinh, gia_tri = _tach_menh_de(sk)
        if thuoc_tinh in su_kien:
            continue
        cach_viet = []
        for c in cum_tu:                          # tên từ khóa -> dùng luôn các cách nói khác của nó
            cach_viet += [c] + (kho.tu_khoa[c]['cach_noi_khac'] if c in kho.tu_khoa else [])
        for cv in sorted(cach_viet, key=lambda x: -len(x)):
            k = khop(cv, tu, kd, kho.tu_vung)
            if k:
                su_kien[thuoc_tinh] = (gia_tri, k[1])
                break
    return su_kien


def suy_dien(su_kien_dau: dict, kho) -> dict:
    biet = {k: v[0] for k, v in su_kien_dau.items()}
    chuoi = []
    co_moi = True
    while co_moi:
        co_moi = False
        for l in kho.luat:
            ket_luan, gia_tri = _tach_menh_de(l['thi'])
            if ket_luan in biet:
                continue                                   # đã biết -> luật trước được ưu tiên
            du = all((tt in biet) if gt == '?' else (biet.get(tt) == gt) for tt, gt in _gia_thiet(l['neu']))
            if not du:
                continue
            biet[ket_luan] = gia_tri_ket_luan(gia_tri, biet)
            chuoi.append({**l, 'ket_luan': f'{ket_luan} = {gia_tri}'})
            co_moi = True
    return {'su_kien_dau': su_kien_dau, 'su_kien': biet, 'chuoi': chuoi}


TEN_DE_DOC = {
    'doi_tuong': 'Đối tượng', 'nhom_tham_gia': 'Nhóm tham gia', 'muc_dong': 'Mức đóng',
    'the_co_gia_tri': 'Thẻ có giá trị', 'muc_huong': 'Mức hưởng theo đối tượng',
    'ty_le_theo_noi_kham': 'Tỷ lệ theo nơi khám', 'duoc_tra': 'Quỹ BHYT trả (thực tế)',
    'dung_tuyen': 'Khám đúng tuyến', 'cap_cuu': 'Cấp cứu', 'hinh_thuc': 'Hình thức điều trị',
    'cap_co_so': 'Cấp cơ sở khám', 'benh_hiem': 'Bệnh hiếm, hiểm nghèo', 'lan_dau': 'Tham gia lần đầu',
}


def ten_de_doc(thuoc_tinh: str) -> str:
    return TEN_DE_DOC.get(thuoc_tinh, thuoc_tinh)

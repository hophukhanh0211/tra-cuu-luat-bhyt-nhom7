"""Đọc 4 file Excel của cơ sở tri thức vào bộ nhớ.

Kết quả là một đối tượng KhoTriThuc gồm:
  van_ban   {mã Khoản: thông tin Khoản}      mã Khoản dạng "12.4" = Điều 12 Khoản 4
  tu_khoa   {tên từ khóa: {cach_noi_khac, lien_quan, nam_o}}
  cau_hoi   danh sách câu hỏi mẫu
  luat      danh sách luật NẾU–THÌ
  su_kien   danh sách (cụm từ, sự kiện)
"""
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import load_workbook

from .xu_ly_cau import tach_tu

THU_MUC_DU_LIEU = Path(__file__).resolve().parent.parent / 'du_lieu'


TU_THONG_DUNG = set('tôi mình em anh chị bạn ông bà con cháu mẹ bố ba má nhà mua bán đi đến về ở thì là có không '
                    'được bị phải muốn cần hỏi nếu khi vì sao thế nào bao nhiêu mấy gì đâu ai năm tháng ngày '
                    'giờ nay mai qua tuần học làm việc tiền phí rồi chưa đã đang sẽ vẫn còn hết mới cũ'.split())


def tach_ds(s) -> list[str]:
    """'a; b ;c' -> ['a', 'b', 'c']"""
    return [x.strip() for x in str(s or '').split(';') if x.strip()]


def _doc_sheet(file, sheet=None) -> list[dict]:
    wb = load_workbook(file, read_only=True)
    ws = wb[sheet] if sheet else wb.active
    dong = list(ws.iter_rows(values_only=True))
    wb.close()
    cot = [str(c).strip() for c in dong[0]]
    return [dict(zip(cot, d)) for d in dong[1:] if any(v is not None for v in d)]


def khoa_sap_xep(ma: str):
    """Sắp xếp mã '7a.2', '12.4', '22.5a' theo đúng thứ tự trong luật."""
    def tach(x):
        so = ''.join(c for c in x if c.isdigit())
        return (int(so) if so else 0, ''.join(c for c in x if not c.isdigit()))
    d, _, k = ma.partition('.')
    return tach(d), tach(k)


@dataclass
class KhoTriThuc:
    van_ban: dict = field(default_factory=dict)
    tu_khoa: dict = field(default_factory=dict)
    cau_hoi: list = field(default_factory=list)
    luat: list = field(default_factory=list)
    su_kien: list = field(default_factory=list)
    tu_vung: set = field(default_factory=set)      # mọi chữ đúng chính tả đã biết (để sửa chính tả)

    def tu_dien(self) -> dict:
        """{tên từ khóa: [tên, cách nói khác 1, ...]} – dùng để tìm từ khóa trong câu hỏi."""
        return {ten: [ten] + tk['cach_noi_khac'] for ten, tk in self.tu_khoa.items()}

    def khoan_cua_dieu(self, dieu: str) -> list[str]:
        return [ma for ma, k in self.van_ban.items() if k['dieu'] == dieu]


def doc_kho(thu_muc: Path = THU_MUC_DU_LIEU) -> KhoTriThuc:
    kho = KhoTriThuc()
    for r in _doc_sheet(thu_muc / 'van_ban.xlsx'):
        ma = f"{r['dieu']}.{r['khoan']}"
        kho.van_ban[ma] = {
            'ma': ma, 'chuong': r['chuong'], 'ten_chuong': r['ten_chuong'],
            'dieu': str(r['dieu']), 'ten_dieu': r['ten_dieu'], 'khoan': str(r['khoan']),
            'noi_dung': str(r['noi_dung'] or ''),
            'bai_bo': 'được bãi bỏ' in str(r['noi_dung'] or '')[:20],
        }
    # câu trả lời bằng lời thường cho từng Khoản (dùng cho ô Kết luận); không có file thì bỏ qua
    if (thu_muc / 'tra_loi_khoan.xlsx').exists():
        for r in _doc_sheet(thu_muc / 'tra_loi_khoan.xlsx'):
            if str(r['ma']) in kho.van_ban:
                kho.van_ban[str(r['ma'])]['tra_loi'] = str(r['tra_loi'] or '')
    for r in _doc_sheet(thu_muc / 'tu_khoa.xlsx'):
        ten = str(r['tu_khoa']).strip()
        kho.tu_khoa[ten] = {
            'cach_noi_khac': tach_ds(r.get('cach_noi_khac')),
            'lien_quan': tach_ds(r.get('lien_quan_toi')),
            'nam_o': [m for m in tach_ds(r.get('nam_o_dieu')) if m in kho.van_ban],
            # vị trí do nhóm gán tay (chắc chắn hơn vị trí máy tự dò theo chữ)
            'chinh': {m for m in tach_ds(r.get('vi_tri_chinh')) if m in kho.van_ban},
        }
    for r in _doc_sheet(thu_muc / 'cau_hoi.xlsx'):
        kho.cau_hoi.append({'stt': r['stt'], 'cau_hoi': str(r['cau_hoi']), 'dap_an': str(r['dap_an'] or ''),
                            'can_cu': tach_ds(r['can_cu']), 'loai': str(r.get('loai') or '')})
    for r in _doc_sheet(thu_muc / 'neu_thi.xlsx', 'luat'):
        kho.luat.append({'ma': str(r['ma']), 'neu': str(r['neu']), 'thi': str(r['thi']), 'can_cu': str(r['can_cu'] or '')})
    for r in _doc_sheet(thu_muc / 'neu_thi.xlsx', 'su_kien'):
        kho.su_kien.append((tach_ds(r['cum_tu']), str(r['su_kien'])))
    # Từ vựng: chữ trong văn bản luật, từ khóa, câu hỏi mẫu và các chữ thông dụng
    for k in kho.van_ban.values():
        kho.tu_vung.update(tach_tu(f"{k['ten_dieu']} {k['noi_dung']}"))
    for ten, tk in kho.tu_khoa.items():
        for c in [ten] + tk['cach_noi_khac']:
            kho.tu_vung.update(tach_tu(c))
    for c in kho.cau_hoi:
        kho.tu_vung.update(tach_tu(c['cau_hoi']))
    kho.tu_vung.update(TU_THONG_DUNG)
    return kho

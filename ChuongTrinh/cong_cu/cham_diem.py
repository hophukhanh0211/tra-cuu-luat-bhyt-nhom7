"""Chấm điểm hệ thống trên bộ câu hỏi đánh giá (du_lieu/cau_hoi_danh_gia.xlsx).

Chạy cả 2 cách tìm cho từng câu:
  - Hệ thống của nhóm (mạng ngữ nghĩa + sửa chính tả)
  - Tìm kiếm thông thường kiểu Ctrl+F (chỉ đếm chữ trùng) – để so sánh
Cách chấm:
  - Đúng top-3: một trong 3 Khoản trả về nằm trong cột can_cu
                (can_cu ghi "12" thì Khoản nào của Điều 12 cũng tính đúng)
  - Đúng top-1: Khoản xếp thứ nhất nằm trong can_cu
  - Câu ngoài lĩnh vực: đúng khi hệ thống trả lời "không tìm thấy"
Kết quả ghi ra du_lieu/ket_qua_danh_gia.xlsx (sheet tong_hop, chi_tiet, thu_he_so).

Cách chạy:  python cong_cu/cham_diem.py        (tập dev – dùng để chỉnh hệ thống)
            python cong_cu/cham_diem.py test   (tập test – chỉ chạy khi đã chốt hệ thống,
                                                ghi du_lieu/ket_qua_test.xlsx)
"""
import sys
from collections import defaultdict
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
from openpyxl import Workbook, load_workbook  # noqa: E402
from openpyxl.styles import Font, PatternFill  # noqa: E402
from tra_cuu.doc_du_lieu import doc_kho, tach_ds  # noqa: E402
from tra_cuu.mang_ngu_nghia import dung_mang  # noqa: E402
from tra_cuu import tra_cuu_ngu_nghia, tim_kiem_thuong  # noqa: E402

TEN_LOAI = {'goc': 'Câu gốc', 'khong_dau': 'Không dấu', 'sai_dau': 'Sai dấu thanh',
            'sai_phu_am': 'Nhầm phụ âm', 'go_nham': 'Gõ thiếu/thừa/nhầm phím', 'loi_telex': 'Lỗi gõ Telex',
            'viet_tat': 'Viết tắt', 'khong_dau_viet_tat': 'Không dấu + viết tắt', 'dong_nghia': 'Từ đồng nghĩa',
            'doi_cach_hoi': 'Hỏi kiểu đời thường', 'cau_that': 'Câu hỏi thật của người dân',
            'ngoai_linh_vuc': 'Ngoài lĩnh vực'}


def trung(ma: str, can_cu: list[str]) -> bool:
    return any(ma == c or (('.' not in c) and ma.split('.')[0] == c) for c in can_cu)


def cham(tra_ve: list[str], can_cu: list[str]) -> tuple[bool, bool]:
    """-> (đúng top-1, đúng top-3)"""
    if not can_cu:                                  # câu ngoài lĩnh vực
        return (not tra_ve, not tra_ve)
    return (bool(tra_ve) and trung(tra_ve[0], can_cu), any(trung(m, can_cu) for m in tra_ve[:3]))


# Tập dev = bộ câu ban đầu + test lần 1, 2, 3 (đã xem câu sai nên gộp vào dev)
FILE_DEV = ('cau_hoi_danh_gia.xlsx', 'cau_hoi_dev_2.xlsx', 'cau_hoi_dev_3.xlsx', 'cau_hoi_dev_4.xlsx')
FILE_TEST = ('cau_hoi_test.xlsx',)


def doc_bo_cau(cac_file=FILE_DEV):
    ds = []
    for ten in cac_file:
        f = GOC / 'du_lieu' / ten
        if not f.exists():
            continue
        hang = list(load_workbook(f, read_only=True).active.iter_rows(values_only=True))
        for r in hang[1:]:
            if r[1]:
                d = dict(zip(hang[0], r))
                # nhóm = câu gốc + mọi biến thể của nó (để bỏ khỏi kho tình huống khi chấm)
                d['_nhom'] = f"{ten}:{d.get('tu_cau_goc') or d['stt']}"
                ds.append(d)
    if cac_file == FILE_DEV:
        ds += cau_that('A')
    return ds


def cau_that(nua):
    """Câu hỏi thật của người dân (cong_cu/cau_hoi_thuc_te.py): nửa 'A' thuộc dev, nửa 'B' thuộc test."""
    sys.path.insert(0, str(GOC / 'cong_cu'))
    from cau_hoi_thuc_te import chia_doi
    a, b = chia_doi()
    return [{'stt': f'{nua}{i}', 'cau_hoi': q, 'can_cu': cc, 'loai_cau': 'cau_that', '_nhom': f'that_{nua}:{i}'}
            for i, (q, cc) in enumerate(a if nua == 'A' else b, 1)]


def tao_kho_tinh_huong(kho):
    """Kho tình huống = mọi câu dev có đáp án (gồm câu thật nửa A)."""
    from tra_cuu.kho_tinh_huong import KhoTinhHuong
    return KhoTinhHuong([(r['cau_hoi'], tach_ds(r['can_cu']), r['_nhom']) for r in doc_bo_cau(FILE_DEV)
                         if r['can_cu']], kho)


def chay(bo_cau, kho, mang, he_so_lan):
    chi_tiet = []
    for c in bo_cau:
        can_cu = tach_ds(c['can_cu'])
        kq = tra_cuu_ngu_nghia.tra_cuu(c['cau_hoi'], kho, mang, he_so_lan=he_so_lan, bo_nhom=c.get('_nhom'))
        nhom = [r['ma'] for r in kq['ket_qua']][:3]
        thuong = tim_kiem_thuong.tra_cuu(c['cau_hoi'], kho)[:3]
        chi_tiet.append({**c, 'nhom': nhom, 'thuong': thuong,
                         'nhom_cham': cham(nhom, can_cu), 'thuong_cham': cham(thuong, can_cu)})
    return chi_tiet


def tong_hop(chi_tiet):
    """-> {loai: [số câu, nhóm top1, nhóm top3, thường top1, thường top3]}"""
    t = defaultdict(lambda: [0, 0, 0, 0, 0])
    for r in chi_tiet:
        for loai in (r['loai_cau'], 'TẤT CẢ'):
            x = t[loai]
            x[0] += 1
            x[1] += r['nhom_cham'][0]
            x[2] += r['nhom_cham'][1]
            x[3] += r['thuong_cham'][0]
            x[4] += r['thuong_cham'][1]
    return t


def pt(a, b):
    return round(100 * a / b, 1) if b else 0.0


def _nho_tu_khoa():
    """Nhớ kết quả tìm từ khóa của mỗi câu để chạy thử nhiều hệ số cho nhanh (không đổi kết quả)."""
    goc = tra_cuu_ngu_nghia.tim_tu_khoa
    nho = {}

    def tim(cau, tu_dien, tu_vung=None):
        if cau not in nho:
            nho[cau] = goc(cau, tu_dien, tu_vung)
        return [dict(t) for t in nho[cau]]
    tra_cuu_ngu_nghia.tim_tu_khoa = tim


def main():
    # 'test': chấm tập test (câu mới, chưa từng dùng để chỉnh) – KHÔNG thử hệ số, dùng hệ số đã chốt trên dev
    la_test = len(sys.argv) > 1 and sys.argv[1] == 'test'
    _nho_tu_khoa()
    kho = doc_kho()
    mang = dung_mang(kho)
    tra_cuu_ngu_nghia.KHO_TH[0] = tao_kho_tinh_huong(kho)
    bo_cau = doc_bo_cau(FILE_TEST if la_test else FILE_DEV)

    # Thử vài hệ số lan truyền để chọn hệ số tốt nhất (chỉ trên tập dev)
    thu = []
    for h in (() if la_test else (0.0, 0.02, 0.05, 0.1)):
        t = tong_hop(chay(bo_cau, kho, mang, h))['TẤT CẢ']
        thu.append((h, pt(t[1], t[0]), pt(t[2], t[0])))

    chi_tiet = chay(bo_cau, kho, mang, tra_cuu_ngu_nghia.HE_SO_LAN)
    t = tong_hop(chi_tiet)

    wb = Workbook()
    dam = Font(bold=True)
    nen = PatternFill('solid', fgColor='DDEBF7')

    ws = wb.active
    ws.title = 'tong_hop'
    ws.append(['Loại câu hỏi', 'Số câu', 'Nhóm – đúng top-1 (%)', 'Nhóm – đúng top-3 (%)',
               'Ctrl+F – đúng top-1 (%)', 'Ctrl+F – đúng top-3 (%)'])
    thu_tu = list(TEN_LOAI) + ['TẤT CẢ']
    print(f'{"Loại":22} {"Số":>4} | {"Nhóm@1":>7} {"Nhóm@3":>7} | {"CtrlF@1":>7} {"CtrlF@3":>7}')
    for loai in thu_tu:
        if loai not in t:
            continue
        n, a, b, c, d = t[loai]
        dong = [TEN_LOAI.get(loai, loai), n, pt(a, n), pt(b, n), pt(c, n), pt(d, n)]
        ws.append(dong)
        print(f'{dong[0]:22} {n:>4} | {dong[2]:>7} {dong[3]:>7} | {dong[4]:>7} {dong[5]:>7}')
    for c in ws[1]:
        c.font, c.fill = dam, nen
    for c in ws[ws.max_row]:
        c.font = dam
    ws.column_dimensions['A'].width = 24
    for col in 'BCDEF':
        ws.column_dimensions[col].width = 22

    ws2 = wb.create_sheet('chi_tiet')
    ws2.append(['stt', 'cau_hoi', 'loai_cau', 'can_cu', 'nhom_tra_ve', 'nhom_dung_top3',
                'ctrlf_tra_ve', 'ctrlf_dung_top3'])
    for r in chi_tiet:
        ws2.append([r['stt'], r['cau_hoi'], TEN_LOAI.get(r['loai_cau']), r['can_cu'],
                    '; '.join(r['nhom']) or '(không tìm thấy)', 'đúng' if r['nhom_cham'][1] else 'SAI',
                    '; '.join(r['thuong']) or '(không tìm thấy)', 'đúng' if r['thuong_cham'][1] else 'SAI'])
    for c in ws2[1]:
        c.font, c.fill = dam, nen
    ws2.column_dimensions['B'].width = 80
    for col in 'CDEFGH':
        ws2.column_dimensions[col].width = 18
    ws2.freeze_panes = 'A2'

    if la_test:
        wb.save(GOC / 'du_lieu' / 'ket_qua_test.xlsx')
        print('\nĐã ghi du_lieu/ket_qua_test.xlsx')
        return

    ws3 = wb.create_sheet('thu_he_so')
    ws3.append(['Hệ số lan truyền', 'Đúng top-1 (%)', 'Đúng top-3 (%)'])
    print('\nHệ số lan truyền -> top1 / top3')
    for h, a, b in thu:
        ws3.append([h, a, b])
        print(f'  {h:g} -> {a} / {b}')
    for c in ws3[1]:
        c.font, c.fill = dam, nen
    for col in 'ABC':
        ws3.column_dimensions[col].width = 20

    wb.save(GOC / 'du_lieu' / 'ket_qua_danh_gia.xlsx')
    print('\nĐã ghi du_lieu/ket_qua_danh_gia.xlsx')


if __name__ == '__main__':
    main()

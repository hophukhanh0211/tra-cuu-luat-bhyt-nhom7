"""Tạo tập TEST du_lieu/cau_hoi_test.xlsx từ cong_cu/cau_hoi_test.py (test lần 4).

  - Test lần 4: test 3 đã gộp vào dev (du_lieu/cau_hoi_dev_4.xlsx). Câu THẬT chỉ gồm CAU_THAT_MOI
    (38 câu mới thu, không sinh biến thể).

  - Sinh biến thể giống tập dev (không dấu, sai dấu, nhầm phụ âm, gõ nhầm, Telex, viết tắt, đồng nghĩa)
    nhưng dùng hạt giống ngẫu nhiên KHÁC tập dev.
  - Kiểm tra: căn cứ phải có trong luật; câu test không được giống câu dev ≥ 80% (tránh "lộ đề").

Cách chạy:  python cong_cu/tao_tap_test.py
"""
import random
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / 'cong_cu'))
from openpyxl import Workbook, load_workbook  # noqa: E402
import tao_bien_the  # noqa: E402
from cau_hoi_test import CAU_HOI_TEST, DOI_CACH_HOI_TEST, NGOAI_LINH_VUC_TEST, CAU_THAT_MOI  # noqa: E402
from cau_hoi_thuc_te import chia_doi  # noqa: E402
from tra_cuu.doc_du_lieu import doc_kho, tach_ds  # noqa: E402

NGUONG_GIONG = 0.8


def can_cu_hop_le(cc: str, kho) -> list[str]:
    """-> danh sách căn cứ KHÔNG có trong luật"""
    dieu = {k['dieu'] for k in kho.van_ban.values()}
    return [c for c in tach_ds(cc) if c not in kho.van_ban and c not in dieu and c.replace('.0', '') not in dieu]


def main():
    kho = doc_kho()
    cau_dev, n_dev = [], 0                  # so với MỌI file dev (bộ ban đầu + test lần 1 đã gộp)
    for ten in ('cau_hoi_danh_gia.xlsx', 'cau_hoi_dev_2.xlsx', 'cau_hoi_dev_3.xlsx', 'cau_hoi_dev_4.xlsx'):
        hang = list(load_workbook(GOC / 'du_lieu' / ten, read_only=True).active.iter_rows(values_only=True))
        n_dev += len(hang) - 1
        cau_dev += [str(dict(zip(hang[0], r))['cau_hoi']).lower() for r in hang[1:]
                    if dict(zip(hang[0], r))['loai_cau'] in ('goc', 'doi_cach_hoi', 'ngoai_linh_vuc', 'cau_that')]

    cau_dev += [q.lower() for q, _cc in chia_doi()[0]]      # nửa A câu thật cũng là dev
    n_dev += len(chia_doi()[0])
    cau_that = list(CAU_THAT_MOI)                      # nửa B câu thật cũ đã nằm trong dev_4
    loi, bo = [], []
    for q, cc in CAU_HOI_TEST + DOI_CACH_HOI_TEST + cau_that:
        sai = can_cu_hop_le(cc, kho)
        if sai:
            loi.append(f'{q} -> căn cứ không có: {sai}')
    if loi:
        print('LỖI căn cứ:', *loi, sep='\n  ')
        sys.exit(1)

    def giong_dev(q):
        q = q.lower()
        tot = max(SequenceMatcher(None, q, d).ratio() for d in cau_dev)
        return tot >= NGUONG_GIONG, tot

    tao_bien_the.rd = random.Random(1612 + 4)        # hạt giống khác dev (7), test 1 (2026), test 2 (1612), test 3 (1615)
    dong = []
    for stt, (q, cc) in enumerate(CAU_HOI_TEST, 1):
        g, tot = giong_dev(q)
        if g:
            bo.append((q, round(tot, 2)))
            continue
        da_co = set()
        for loai, cau in tao_bien_the.bien_the(q).items():
            if cau.strip().lower() in da_co:
                continue
            da_co.add(cau.strip().lower())
            dong.append((cau, cc, loai, f'T{stt}'))
    for q, cc in DOI_CACH_HOI_TEST:
        g, tot = giong_dev(q)
        if g:
            bo.append((q, round(tot, 2)))
            continue
        dong.append((q, cc, 'doi_cach_hoi', ''))
    for q, cc in cau_that:
        g, tot = giong_dev(q)
        if g:
            bo.append((q, round(tot, 2)))
            continue
        dong.append((q, cc, 'cau_that', ''))
    for q in NGOAI_LINH_VUC_TEST:
        g, tot = giong_dev(q)
        if g:
            bo.append((q, round(tot, 2)))
            continue
        dong.append((q, '', 'ngoai_linh_vuc', ''))

    wb = Workbook()
    ws = wb.active
    ws.title = 'cau_hoi_test'
    ws.append(['stt', 'cau_hoi', 'can_cu', 'loai_cau', 'tu_cau_goc'])
    for i, (cau, cc, loai, stt) in enumerate(dong, 1):
        ws.append([i, cau, cc, loai, stt])
    ws.column_dimensions['B'].width = 90
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 20
    ws.freeze_panes = 'A2'
    wb.save(GOC / 'du_lieu' / 'cau_hoi_test.xlsx')
    print(f'Tập test: {len(dong)} câu {dict(Counter(d[2] for d in dong))}')
    print(f'Dev {n_dev} : Test {len(dong)} = {n_dev / (n_dev + len(dong)):.0%} : {len(dong) / (n_dev + len(dong)):.0%}')
    if bo:
        print(f'Đã bỏ {len(bo)} câu quá giống câu dev:', *bo, sep='\n  ')


if __name__ == '__main__':
    main()

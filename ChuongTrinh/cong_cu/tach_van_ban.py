"""Tách văn bản hợp nhất Luật BHYT (file Word) thành từng Khoản -> du_lieu/van_ban.xlsx

Cách chạy:  python cong_cu/tach_van_ban.py
Mỗi dòng của file kết quả là 1 Khoản (các Điểm a, b, c... nằm chung trong Khoản đó).
Điều không chia Khoản thì khoan = 0.
"""
import re
from pathlib import Path
from docx import Document
from openpyxl import Workbook

GOC = Path(__file__).resolve().parent.parent
FILE_LUAT = GOC / 'du_lieu' / 'goc' / 'Luat_BHYT_VBHN_40-2026.docx'
FILE_RA = GOC / 'du_lieu' / 'van_ban.xlsx'

RE_CHUONG = re.compile(r'^Chương\s+([IVXLC]+)\s*$')
RE_DIEU = re.compile(r'^Điều\s+(\d+[a-z]?)\.\s*(.+)$')
RE_KHOAN = re.compile(r'^(\d+[a-z]?)\.\s+(.*)$')
RE_CHU_THICH = re.compile(r'\[\d+\]')          # dấu chú thích [12] trong văn bản hợp nhất


def doc_cac_dong():
    dong = [p.text.strip() for p in Document(FILE_LUAT).paragraphs if p.text.strip()]
    bat_dau = next(i for i, d in enumerate(dong) if RE_CHUONG.match(d))
    dieu_cuoi = max(i for i, d in enumerate(dong) if d.startswith('Điều 52.'))
    ket_thuc = next(i for i in range(dieu_cuoi, len(dong)) if dong[i].startswith('[1]'))
    return [RE_CHU_THICH.sub('', d).strip() for d in dong[bat_dau:ket_thuc]]


def tach():
    ket_qua = []                 # danh sách các Khoản
    chuong = ten_chuong = dieu = ten_dieu = None
    cho_ten_chuong = False
    hien_tai = None              # Khoản đang đọc
    for d in doc_cac_dong():
        if m := RE_CHUONG.match(d):
            chuong, cho_ten_chuong = m.group(1), True
            continue
        if cho_ten_chuong:
            ten_chuong, cho_ten_chuong = d, False
            continue
        if m := RE_DIEU.match(d):
            dieu, ten_dieu = m.group(1), m.group(2).strip()
            hien_tai = None
            continue
        m = RE_KHOAN.match(d)
        if m and dieu is not None:
            hien_tai = {'chuong': chuong, 'ten_chuong': ten_chuong, 'dieu': dieu, 'ten_dieu': ten_dieu,
                        'khoan': m.group(1), 'noi_dung': d}
            ket_qua.append(hien_tai)
            continue
        if hien_tai is None:     # Điều không có Khoản, hoặc câu dẫn trước Khoản 1
            hien_tai = {'chuong': chuong, 'ten_chuong': ten_chuong, 'dieu': dieu, 'ten_dieu': ten_dieu,
                        'khoan': '0', 'noi_dung': d}
            ket_qua.append(hien_tai)
        else:                    # Điểm a), b)... hoặc đoạn tiếp theo -> nối vào Khoản hiện tại
            hien_tai['noi_dung'] += '\n' + d
    return ket_qua


def ghi_excel(ds):
    wb = Workbook(); ws = wb.active; ws.title = 'van_ban'
    cot = ['chuong', 'ten_chuong', 'dieu', 'ten_dieu', 'khoan', 'noi_dung']
    ws.append(cot)
    for k in ds:
        ws.append([k[c] for c in cot])
    for c, w in zip('ABCDEF', [8, 30, 6, 40, 6, 120]):
        ws.column_dimensions[c].width = w
    wb.save(FILE_RA)


if __name__ == '__main__':
    ds = tach()
    ghi_excel(ds)
    print(f'Đã tách {len(set(k["dieu"] for k in ds))} Điều, {len(ds)} Khoản -> {FILE_RA.name}')

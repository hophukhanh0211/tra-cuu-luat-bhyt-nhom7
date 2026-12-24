"""Chấm điểm hệ thống (Kiến trúc Hybrid RAG mới: Vector Search + LLM)
trên bộ câu hỏi đánh giá (du_lieu/cau_hoi_danh_gia.xlsx hoặc cau_hoi_test.xlsx).

Cách chạy:  python cong_cu/cham_diem.py        (tập dev)
            python cong_cu/cham_diem.py test   (tập test)
"""
import sys
import pickle
from collections import defaultdict
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))

from openpyxl import Workbook, load_workbook  # noqa: E402
from tra_cuu.doc_du_lieu import doc_kho, tach_ds  # noqa: E402
from tra_cuu import tim_kiem_thuong  # noqa: E402
from tra_cuu.llm import search_kb  # noqa: E402

TEN_LOAI = {
    'goc': 'Câu gốc', 'khong_dau': 'Không dấu', 'sai_dau': 'Sai dấu thanh',
    'sai_phu_am': 'Nhầm phụ âm', 'go_nham': 'Gõ thiếu/thừa/nhầm phím', 'loi_telex': 'Lỗi gõ Telex',
    'viet_tat': 'Viết tắt', 'khong_dau_viet_tat': 'Không dấu + viết tắt', 'dong_nghia': 'Từ đồng nghĩa',
    'doi_cach_hoi': 'Hỏi kiểu đời thường', 'cau_that': 'Câu hỏi thật của người dân',
    'ngoai_linh_vuc': 'Ngoài lĩnh vực'
}

def trung(ma: str, can_cu: list[str]) -> bool:
    return any(ma == c or (('.' not in c) and ma.split('.')[0] == c) for c in can_cu)

def cham(tra_ve: list[str], can_cu: list[str]) -> tuple[bool, bool]:
    """-> (đúng top-1, đúng top-3)"""
    if not can_cu:  # câu ngoài lĩnh vực
        return (not tra_ve, not tra_ve)
    return (bool(tra_ve) and trung(tra_ve[0], can_cu), any(trung(m, can_cu) for m in tra_ve[:3]))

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
                d['_nhom'] = f"{ten}:{d.get('tu_cau_goc') or d['stt']}"
                ds.append(d)
    if cac_file == FILE_DEV:
        ds += cau_that('A')
    return ds

def cau_that(nua):
    sys.path.insert(0, str(GOC / 'cong_cu'))
    from cau_hoi_thuc_te import chia_doi
    a, b = chia_doi()
    return [{'stt': f'{nua}{i}', 'cau_hoi': q, 'can_cu': cc, 'loai_cau': 'cau_that', '_nhom': f'that_{nua}:{i}'}
            for i, (q, cc) in enumerate(a if nua == 'A' else b, 1)]

def load_kb():
    kb_path = GOC / 'embedding' / 'data' / 'embeddings_data.pkl'
    if not kb_path.exists():
        kb_path = GOC / 'du_lieu' / 'embeddings_data.pkl'
    if not kb_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file KB embeddings. Vui lòng kiểm tra lại đường dẫn!")
    with open(kb_path, 'rb') as f:
        return pickle.load(f)

def chay_danh_gia(bo_cau, kho, model, knowledge_base):
    chi_tiet = []
    for c in bo_cau:
        can_cu = tach_ds(c['can_cu'])
        query = c['cau_hoi']

        # 1. Chạy Vector Search theo đúng luồng llm.py trong app.py
        top_indices = search_kb(query, model, knowledge_base)

        # Lấy danh sách ID Khoản luật từ top_indices (ví dụ: '12.4')
        nhom = []
        for idx in top_indices:
            chunk = knowledge_base['chunks'][idx]
            m = chunk.get('article_id') or chunk.get('id')
            if m and m not in nhom:
                nhom.append(m)

        # 2. Chạy tìm kiếm Ctrl+F để đối chứng
        thuong = tim_kiem_thuong.tra_cuu(query, kho)[:3]

        chi_tiet.append({
            **c,
            'nhom': nhom,
            'thuong': thuong,
            'nhom_cham': cham(nhom, can_cu),
            'thuong_cham': cham(thuong, can_cu)
        })
    return chi_tiet

def tong_hop(chi_tiet):
    t = defaultdict(lambda: [0, 0, 0, 0, 0])
    for c in chi_tiet:
        loai = c.get('loai_cau', 'khac')
        s = t[loai]
        s[0] += 1
        if c['nhom_cham'][0]: s[1] += 1
        if c['nhom_cham'][1]: s[2] += 1
        if c['thuong_cham'][0]: s[3] += 1
        if c['thuong_cham'][1]: s[4] += 1
    return t

def ghi_ket_qua(chi_tiet, ten_file):
    wb = Workbook()
    ws = wb.active
    ws.title = "tong_hop"

    ws.append(['Loại câu hỏi', 'Số câu', 'Hybrid Top-1', 'Hybrid Top-3', 'Ctrl+F Top-1', 'Ctrl+F Top-3'])

    t = tong_hop(chi_tiet)
    for loai, (sl, h1, h3, t1, t3) in t.items():
        ten = TEN_LOAI.get(loai, loai)
        ws.append([ten, sl, h1/sl if sl else 0, h3/sl if sl else 0, t1/sl if sl else 0, t3/sl if sl else 0])

    out_path = GOC / 'du_lieu' / ten_file
    wb.save(out_path)
    print(f" Đã ghi kết quả đánh giá vào: {out_path}")

if __name__ == '__main__':
    is_test = len(sys.argv) > 1 and sys.argv[1] == 'test'
    cac_file = FILE_TEST if is_test else FILE_DEV
    ten_out = 'ket_qua_test.xlsx' if is_test else 'ket_qua_danh_gia.xlsx'

    print(" Đang đọc cơ sở dữ liệu Kho thô...")
    kho = doc_kho()

    print(" Đang tải Vector Knowledge Base & Model Embedding...")
    knowledge_base = load_kb()

    # Model embedding sử dụng cấu hình từ app.py hoặc mặc định
    import os
    model_name = os.getenv('EMBEDDING_MODEL', 'bkai-foundation-models/vietnamese-bi-encoder')
    model = SentenceTransformer(model_name)

    print(f" Đang đọc bộ câu hỏi ({'TEST' if is_test else 'DEV'})...")
    bo_cau = doc_bo_cau(cac_file)

    print(f" Đang chạy đánh giá {len(bo_cau)} câu hỏi...")
    chi_tiet = chay_danh_gia(bo_cau, kho, model, knowledge_base)

    ghi_ket_qua(chi_tiet, ten_out)
    print(" Hoàn thành đánh giá thành công!")

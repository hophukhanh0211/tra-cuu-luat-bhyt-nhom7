"""Bài toán 2 – Tra cứu theo ngữ nghĩa bằng LAN TRUYỀN KÍCH HOẠT trên mạng ngữ nghĩa.

Các bước:
  1. Tiền xử lý: tìm các từ khóa có trong câu hỏi (có xử lý sai chính tả)       -> mức kích hoạt 1
  2. Lan truyền 1 bước: kích hoạt các từ khóa liên quan                           -> mức HE_SO_LAN (0,5)
  3. Mỗi từ khóa đang được kích hoạt cộng (mức kích hoạt × độ đặc trưng) vào các Khoản chứa nó.
     Độ đặc trưng = 1 / (1 + ln(số Khoản chứa từ khóa)): từ khóa có ở 1 Khoản -> 1,
     từ khóa chung chung có ở 40 Khoản -> khoảng 0,2 (ít giá trị phân biệt).
  4. Cộng thêm HE_SO_CHU × tỷ lệ chữ của câu hỏi có trong Khoản (để phân biệt các Khoản gần bằng điểm)
  5. Xếp hạng các Khoản theo tổng điểm, lấy SO_KET_QUA Khoản cao nhất
  6. Ghi lại đường đi để giải thích: từ khóa -> (từ khóa liên quan) -> Khoản
Nếu câu hỏi thuộc lĩnh vực nhưng không có từ khóa nào: xếp hạng theo tỷ lệ chữ trùng (phương án dự phòng).
"""
import math
import re
from difflib import SequenceMatcher
from .tra_cuu_quy_dinh import tra_theo_dieu
from .bm25 import ChiMucBM25, mo_rong
from .loai_cau_hoi import khoan_phu_hop, loai_cua
from .khung_cau_hoi import nhan_dien, trong_khung, DIEU_NGOAI_LE, KHUNG_CO_NGOAI_LE
from .xu_ly_cau import _tu_vung_khong_dau, bo_dau, chuan_hoa_cau, tach_tu, tim_tu_khoa, khop

# ---- Các hệ số của hàm chấm điểm (nguồn gốc: xem README, mục "Cơ sở lý thuyết") ----
# Điểm Khoản = Σ_từ khóa [mức kích hoạt × độ đặc trưng (IDF) × hệ số chính/phụ] + HE_SO_CHU × tỷ lệ chữ trùng
#  - mức kích hoạt: đỉnh nguồn = 1, đỉnh lan tới = HE_SO_LAN (lan truyền kích hoạt, Collins & Loftus 1975;
#    áp dụng cho truy hồi thông tin: Crestani 1997, có hệ số suy giảm và giới hạn số bước lan)
#  - độ đặc trưng: IDF của Spärck Jones (1972), chuẩn hóa về [0, 1]
#  - tỷ lệ chữ trùng: so khớp theo mức độ trùng (coordination level matching, Salton & McGill 1983)
#  - điểm khớp chữ BM25: Robertson & Walker 1994, k1 = 1,2, b = 0,75 theo mặc định của tài liệu (bm25.py)
#  - ưu tiên đúng loại thông tin câu hỏi cần: phân loại câu hỏi theo kiểu câu trả lời, Li & Roth 2002
#    (loai_cau_hoi.py)
#  - HE_SO_LAN, HE_SO_KHOP, HE_SO_LOAI, HE_SO_PHU: KHÔNG lấy từ tài liệu, mà chọn bằng khảo sát thực nghiệm
#    có kiểm định chéo 5 phần (5-fold) trên tập dev 3.422 câu (NHAT_KY_CAI_TIEN.md)
# Điểm Khoản (bản cuối) = Σ_từ khóa [mức kích hoạt × IDF × hệ số chính/phụ]
#                        + HE_SO_KHOP × BM25 chuẩn hóa + HE_SO_LOAI × (Khoản có đúng loại thông tin cần)
HE_SO_LAN = 0.02      # mức kích hoạt của từ khóa liên quan (lan 1 bước)
HE_SO_CHU = 0.8       # trọng số của tỷ lệ chữ trùng (cách cũ)
HE_SO_KHOP = 0.8      # trọng số của điểm khớp chữ BM25 (cách mới)
HE_SO_LOAI = 0.2      # cộng thêm cho Khoản có đúng loại thông tin câu hỏi cần (loai_cau_hoi.py)
HE_SO_TH = 0.0        # trọng số phiếu của kho tình huống (CBR, kho_tinh_huong.py)
HE_SO_TU_KHUNG = 0.5  # từ khóa nằm gọn trong phần KHUNG câu hỏi (khung_cau_hoi.py) nhân hệ số này
HE_SO_KHUNG = 1.0     # cộng cho Khoản thuộc Điều ứng viên của khung câu hỏi
HE_SO_NGOAI_LE = 0.5  # ngoại lệ thắng quy định chung: cộng cho Khoản Điều 23 khi hỏi chuyện chi trả
HE_SO_NGOAI_Y = 1.0   # từ khóa nằm NGOÀI ý chính của câu dài được nhân hệ số này (1 = không phân biệt)
CACH_GOP = ['cong']   # 'cong': cộng điểm có hệ số;  'rrf': gộp thứ hạng (Cormack và cộng sự 2009, k = 60)
KHO_TH = [None]       # kho tình huống đang dùng (app / cham_diem nạp vào)
CACH_KHOP = ['bm25']  # 'bm25' (mới) hoặc 'chu_trung' (cũ) – để so sánh
SO_KET_QUA = 3

# Câu hỏi phải có ít nhất 1 từ thuộc lĩnh vực, nếu không coi là câu ngoài lĩnh vực
TU_LINH_VUC = ['bảo hiểm', 'bhyt', 'khám', 'chữa bệnh', 'bệnh', 'thẻ', 'viện', 'thuốc', 'y tế',
               'hưởng', 'chi trả', 'thanh toán', 'quỹ', 'cấp cứu', 'trạm', 'phòng khám', 'trái tuyến',
               'đúng tuyến', 'mức đóng', 'mức hưởng', 'mang thai', 'phẫu thuật', 'mổ',
               'mức tham chiếu', 'trốn đóng', 'chậm đóng', 'khiếu nại', 'tranh chấp', 'thanh tra', 'liệt sĩ',
               'người có công', 'bác sĩ', 'tái khám', 'chuyển viện', 'vssid', 'bhxh',
               'mất thẻ', 'làm thẻ', 'đổi thẻ', 'cấp thẻ', 'thẻ giấy']
# Chữ bỏ dấu dễ nhầm với chữ thông dụng -> khi gõ không dấu thì không dùng để xét lĩnh vực
KD_DE_NHAM = {'the', 'dong', 'huong', 'quy', 'dieu', 'tram', 'mo', 'vien', 'khoan', 'benh'}


HE_SO_PHU = 0.2  # Khoản máy tự dò (không gán tay) chỉ nhận một phần điểm
NGUONG_DU_PHONG = 0.5  # phương án dự phòng: Khoản phải chứa ít nhất 50% chữ của câu hỏi


TONG_KHOAN = [242]    # số Khoản còn hiệu lực (N), cập nhật mỗi lần tra cứu


def do_dac_trung(so_khoan: int, tong: int = None) -> float:
    """IDF chuẩn hóa: ln(N / n) / ln(N)  (Spärck Jones 1972).
    n = số Khoản có từ khóa, N = tổng số Khoản. Từ khóa chỉ ở 1 Khoản -> 1; có ở mọi Khoản -> 0."""
    tong = tong or TONG_KHOAN[0]
    return math.log(tong / min(max(so_khoan, 1), tong)) / math.log(tong)


# Các loại bảo hiểm khác: có chữ "bảo hiểm" nhưng không phải BHYT
BAO_HIEM_KHAC = ['bảo hiểm nhân thọ', 'bảo hiểm xe', 'bảo hiểm ô tô', 'bảo hiểm xe máy', 'bảo hiểm du lịch',
                 'bảo hiểm cháy nổ', 'bảo hiểm tài sản', 'bảo hiểm nhà', 'bảo hiểm hàng hóa', 'bảo hiểm vật chất',
                 'bảo hiểm trách nhiệm dân sự']


def thuoc_linh_vuc(cau: str, tu_vung=None, tim_thay=None) -> bool:
    """Câu hỏi có ít nhất 1 từ thuộc lĩnh vực BHYT không (có xét gõ không dấu và gõ nhầm).
    tim_thay: các từ khóa đã khớp – câu khớp từ 2 từ khóa CHỦ ĐỀ trở lên cũng coi là thuộc lĩnh vực."""
    tu = tach_tu(cau)
    kd = [bo_dau(t) for t in tu]
    if any(khop(w, tu, kd) for w in BAO_HIEM_KHAC) and not any(khop(w, tu, kd) for w in ['y tế', 'bhyt', 'khám', 'bệnh']):
        return False
    if any(khop(w, tu, kd) for w in TU_LINH_VUC):
        return True
    if any(k.startswith('bhy') or k in ('bhty', 'bhtyt') for k in kd):      # "BHYc", "BHYy", "BHỶT"
        return True
    if tim_thay and len({t['tu_khoa'] for t in tim_thay if not t['tu_khoa'].startswith('hỏi ')}) >= 2:
        return True
    # chữ đơn gõ không dấu ("kham", "thuoc") hoặc gõ nhầm 1 chữ cái ("khán", "bhyy")
    don = {bo_dau(w) for w in TU_LINH_VUC if ' ' not in w}
    for t, k in zip(tu, kd):
        if t == k and k in don and k not in KD_DE_NHAM:
            return True
        if tu_vung is not None and (t in tu_vung or k in _tu_vung_khong_dau(tu_vung)):
            continue                     # chữ có thật (ví dụ "khong") thì không coi là gõ nhầm
        if len(k) >= 4 and k not in KD_DE_NHAM and any(
                len(w) >= 4 and SequenceMatcher(None, k, w).ratio() >= 0.8 for w in don):
            return True
    return False


_CHU_CUA_KHOAN = {}


def _chu_trung(cau_tu: set, k: dict) -> float:
    """Tỷ lệ chữ của câu hỏi xuất hiện trong Khoản (0..1)."""
    if not cau_tu:
        return 0.0
    chu = _CHU_CUA_KHOAN.get(id(k))
    if chu is None:                                   # nhớ lại để lần sau khỏi tách chữ
        chu = _CHU_CUA_KHOAN[id(k)] = {bo_dau(t) for t in tach_tu(f"{k['ten_dieu']} {k['noi_dung']}")}
    return len(cau_tu & chu) / len(cau_tu)


_CHI_MUC = {}


def chi_muc(kho):
    if id(kho) not in _CHI_MUC:
        _CHI_MUC[id(kho)] = ChiMucBM25(kho)
    return _CHI_MUC[id(kho)]


def ranh_gioi_y_chinh(cau: str) -> int:
    """Câu dài (≥ 12 chữ) thường kể hoàn cảnh trước rồi mới hỏi: "Mẹ tôi 60 tuổi ở nhà, muốn mua BHYT thì...".
    Ý chính (question focus, Moldovan và cộng sự 2000) = phần sau dấu phẩy / chữ "thì" cuối cùng.
    -> số chữ đứng TRƯỚC ý chính (0 = cả câu là ý chính)."""
    tu = tach_tu(cau)
    if len(tu) < 12:
        return 0
    m = max(cau.rfind(','), cau.rfind(';'))
    bien = len(tach_tu(cau[:m])) if m > 0 else 0
    if 'thì' in tu:
        bien = max(bien, len(tu) - 1 - tu[::-1].index('thì'))
    return bien if bien <= len(tu) - 3 else 0


def _rrf(*bang_diem, k: int = 60) -> dict:
    """Reciprocal Rank Fusion: điểm = Σ 1 / (k + thứ hạng) qua các bảng xếp hạng."""
    tong = {}
    for b in bang_diem:
        for hang, ma in enumerate(sorted(b, key=lambda m: -b[m]), 1):
            tong[ma] = tong.get(ma, 0.0) + 1 / (k + hang)
    return tong


def tra_cuu(cau_hoi: str, kho, mang, he_so_lan: float = None, so_ket_qua: int = SO_KET_QUA,
            trong_linh_vuc: bool = False, he_so_khop: float = None, he_so_loai: float = None,
            he_so_th: float = None, he_so_ngoai_y: float = None, bo_nhom=None,
            he_so_tu_khung: float = None, he_so_khung: float = None, he_so_ngoai_le: float = None) -> dict:
    """bo_nhom: khi đánh giá, bỏ khỏi kho tình huống các câu cùng nhóm với câu đang chấm."""
    """trong_linh_vuc=True: câu hỏi tiếp theo trong hội thoại về BHYT -> bỏ qua bước kiểm tra lĩnh vực."""
    he_so_lan = HE_SO_LAN if he_so_lan is None else he_so_lan
    he_so_khop = HE_SO_KHOP if he_so_khop is None else he_so_khop
    he_so_loai = HE_SO_LOAI if he_so_loai is None else he_so_loai
    he_so_th = HE_SO_TH if he_so_th is None else he_so_th
    he_so_ngoai_y = HE_SO_NGOAI_Y if he_so_ngoai_y is None else he_so_ngoai_y
    he_so_tu_khung = HE_SO_TU_KHUNG if he_so_tu_khung is None else he_so_tu_khung
    he_so_khung = HE_SO_KHUNG if he_so_khung is None else he_so_khung
    he_so_ngoai_le = HE_SO_NGOAI_LE if he_so_ngoai_le is None else he_so_ngoai_le
    TONG_KHOAN[0] = sum(1 for k in kho.van_ban.values() if not k['bai_bo'])
    ket_qua = {'cau_hoi': cau_hoi, 'tu_khoa': [], 'kich_hoat': {}, 'ket_qua': [], 'ngoai_linh_vuc': False,
               'theo_dieu': []}
    # Bước 0: chuẩn hóa – bung chữ viết tắt, sửa chữ gõ Telex lỗi
    cau_hoi, ket_qua['chuan_hoa'] = chuan_hoa_cau(cau_hoi, kho.tu_vung)
    ket_qua['cau_chuan_hoa'] = cau_hoi

    # Hỏi thẳng số Điều -> dùng Bài toán 1
    theo_dieu = tra_theo_dieu(cau_hoi, kho)
    if theo_dieu:
        ket_qua['theo_dieu'] = theo_dieu
        ket_qua['ket_qua'] = [{'ma': ma, 'diem': None, 'duong_di': [f'Hỏi trực tiếp Điều {kho.van_ban[ma]["dieu"]}']}
                              for ma in theo_dieu]
        return ket_qua

    # Bước 1: từ khóa trong câu hỏi -> kích hoạt mức 1
    tim_thay = tim_tu_khoa(cau_hoi, kho.tu_dien(), kho.tu_vung)
    if not trong_linh_vuc and not thuoc_linh_vuc(cau_hoi, kho.tu_vung, tim_thay):
        ket_qua['ngoai_linh_vuc'] = True
        return ket_qua
    ket_qua['tu_khoa'] = tim_thay
    bien = ranh_gioi_y_chinh(cau_hoi)
    ket_qua['ranh_gioi_y_chinh'] = bien
    # Khung câu hỏi: từ khóa nằm gọn trong phần "cách hỏi" chỉ được một phần mức kích hoạt
    ket_qua['khung'] = khung = nhan_dien(cau_hoi)
    kich_hoat, tk_khung = {}, set()
    for t in tim_thay:
        muc = he_so_ngoai_y if 0 <= t.get('tu', 0) < bien else 1.0
        if t.get('tu', -1) >= 0 and trong_khung(t['tu'], t['tu'] + len(tach_tu(t['doan'])), khung):
            muc *= he_so_tu_khung
            tk_khung.add(t['tu_khoa'])
        if t['tu_khoa'] not in kich_hoat or muc > kich_hoat[t['tu_khoa']][0]:
            kich_hoat[t['tu_khoa']] = (muc, None)                        # từ khóa -> (mức, lan từ đâu)
    ket_qua['tu_khoa_trong_khung'] = sorted(tk_khung)

    # Bước 2: lan truyền 1 bước sang từ khóa liên quan
    for t in list(kich_hoat):
        for lq in sorted(mang.lien_quan.get(t, ())):
            if lq not in kich_hoat:                                      # đã kích hoạt mức cao hơn thì giữ
                kich_hoat[lq] = (he_so_lan * kich_hoat[t][0], t)
    ket_qua['kich_hoat'] = kich_hoat

    # Bước 3: cộng điểm cho các Khoản (mức kích hoạt × độ đặc trưng của từ khóa)
    diem, duong_di, dac_trung_tk = {}, {}, {}
    for t, (muc, tu_dau) in kich_hoat.items():
        noi = mang.nam_o.get(t, ())
        dac_trung = dac_trung_tk[t] = do_dac_trung(len(noi))
        chinh = mang.chinh.get(t) or set()
        for ma in noi:
            if kho.van_ban[ma]['bai_bo']:
                continue
            he_so = 1.0 if (not chinh or ma in chinh) else HE_SO_PHU
            diem[ma] = diem.get(ma, 0.0) + muc * dac_trung * he_so
            duong_di.setdefault(ma, []).append(f'{tu_dau} → {t}' if tu_dau else t)
    ket_qua['dac_trung'] = dac_trung_tk
    ket_qua['diem_tu_khoa'] = dict(diem)

    du_phong = not tim_thay
    diem_chu = {}
    if CACH_KHOP[0] == 'bm25':
        # Bước 4 (mới): điểm khớp chữ BM25 cho MỌI Khoản (câu hỏi đã mở rộng bằng từ đồng nghĩa)
        tu_mo_rong, ket_qua['dong_nghia'] = mo_rong(tach_tu(cau_hoi))
        bm = chi_muc(kho).cham(tu_mo_rong)
        # Bước 4b: kho tình huống – các câu hỏi mẫu giống nhất bỏ phiếu cho Khoản của chúng
        phieu, ket_qua['tinh_huong'] = ({}, [])
        if KHO_TH[0] is not None and (he_so_th or CACH_GOP[0] == 'rrf'):
            phieu, ket_qua['tinh_huong'] = KHO_TH[0].bo_phieu(cau_hoi, bo_nhom)
        if CACH_GOP[0] == 'rrf':
            diem_tk = dict(diem)
            diem = _rrf(*[b for b in (diem_tk, bm, phieu) if b])
        for ma, r in bm.items():
            if CACH_GOP[0] != 'rrf':
                diem[ma] = diem.get(ma, 0.0) + he_so_khop * r
            diem_chu[ma] = he_so_khop * r
            if ma not in duong_di:
                duong_di[ma] = [f'khớp chữ với Khoản ({round(100 * r)}% so với Khoản khớp nhất)']
        for ma, p in phieu.items():
            if kho.van_ban[ma]['bai_bo']:
                continue
            if CACH_GOP[0] != 'rrf':
                diem[ma] = diem.get(ma, 0.0) + he_so_th * p
            duong_di.setdefault(ma, []).append(f'câu hỏi mẫu giống bỏ phiếu ({p:.2f})')
        if CACH_GOP[0] == 'rrf':
            he_so_loai = he_so_loai / 60      # cùng thang điểm với RRF
        # Bước 5: câu hỏi cần loại thông tin gì -> ưu tiên Khoản có loại thông tin đó
        ket_qua['loai_cau_hoi'] = loai = loai_cua(cau_hoi)
        for ten in loai:
            for ma in list(diem):
                if khoan_phu_hop(ma, kho.van_ban[ma], ten):
                    diem[ma] += he_so_loai
                    duong_di[ma].append(f'đúng loại: {ten}')
        # Bước 6: khung câu hỏi -> ưu tiên Khoản thuộc Điều ứng viên của khung
        if he_so_khung:
            for k in khung:
                for ma in list(diem):
                    if kho.van_ban[ma]['dieu'] in k['dieu']:
                        diem[ma] += he_so_khung
                        duong_di[ma].append(f'đúng khung: {k["ten"]}')
        # Bước 7: ngoại lệ thắng quy định chung – hỏi chuyện chi trả mà NỘI DUNG thuộc trường hợp
        # không được hưởng (Điều 23) thì Khoản Điều 23 đó được ưu tiên
        if he_so_ngoai_le and any(k['ten'] in KHUNG_CO_NGOAI_LE for k in khung):
            for t, (muc, tu_dau) in kich_hoat.items():
                if tu_dau is not None or t in tk_khung:
                    continue
                for ma in (mang.chinh.get(t) or mang.nam_o.get(t, ())):
                    v = kho.van_ban[ma]
                    if v['dieu'] == DIEU_NGOAI_LE and not v['bai_bo'] and ma in diem:
                        diem[ma] += he_so_ngoai_le
                        duong_di[ma].append(f'ngoại lệ (Điều 23) thắng quy định chung: {t}')
        xep = sorted(diem, key=lambda ma: -diem[ma])
        ket_qua['ket_qua'] = [{'ma': ma, 'diem': round(diem[ma], 2), 'duong_di': duong_di[ma]}
                              for ma in xep[:so_ket_qua]]
        ket_qua.update(du_phong=du_phong, diem_chu=diem_chu, xep_hang=xep, tat_ca_diem=diem)
        return ket_qua

    # Bước 4 (cũ): cộng điểm chữ trùng (không có từ khóa nào thì dùng chữ trùng cho mọi Khoản)
    cau_tu = {bo_dau(t) for t in tach_tu(cau_hoi)}
    for ma, k in kho.van_ban.items():
        if k['bai_bo'] or (ma not in diem and not du_phong):
            continue
        r = _chu_trung(cau_tu, k)
        if du_phong and r < NGUONG_DU_PHONG:
            continue
        diem[ma] = diem.get(ma, 0.0) + HE_SO_CHU * r
        diem_chu[ma] = HE_SO_CHU * r
        if du_phong:
            duong_di[ma] = [f'trùng {round(100 * r)}% chữ với câu hỏi']

    # Bước 5: xếp hạng
    xep = sorted(diem, key=lambda ma: -diem[ma])
    ket_qua['ket_qua'] = [{'ma': ma, 'diem': round(diem[ma], 2), 'duong_di': duong_di[ma]} for ma in xep[:so_ket_qua]]
    ket_qua['du_phong'] = du_phong
    ket_qua['diem_chu'] = diem_chu
    ket_qua['xep_hang'] = xep
    ket_qua['tat_ca_diem'] = diem
    return ket_qua


def da_hieu_la(ket_qua: dict) -> list[str]:
    return ket_qua.get('chuan_hoa', []) + _sua_tu_khoa(ket_qua)


def _sua_tu_khoa(ket_qua: dict) -> list[str]:
    """Các chỗ máy đã tự sửa (gõ không dấu, sai chính tả) để hiện 'Đã hiểu là: …'."""
    return [f'"{t["doan"]}" → {t["cach_viet"]}' for t in ket_qua['tu_khoa'] if t['kieu'] != 'dung']

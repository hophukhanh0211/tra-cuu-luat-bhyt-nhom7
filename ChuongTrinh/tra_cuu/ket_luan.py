"""Kết luận: trả lời thẳng câu hỏi, giải thích bằng lời thường và trích đúng quy định.

Kết luận chỉ dựa trên Khoản mà từ khóa của câu hỏi trỏ tới (tri thức trong mạng ngữ nghĩa),
không dựa trên Khoản chỉ trùng chữ. Gồm:
- tra_loi: câu trả lời thẳng. Lấy theo thứ tự ưu tiên:
    1. kết quả suy diễn NẾU–THÌ (ví dụ: quỹ BHYT trả 32%);
    2. khung câu hỏi "có được chi trả không": Khoản thuộc Điều 23 → "Không", Điều 21/22 → "Có";
       câu hỏi "có phải tham gia không" mà Khoản thuộc Điều 12 → "Có";
    3. đáp án câu hỏi mẫu gần giống (nếu cùng căn cứ);
    4. câu trả lời lời thường soạn sẵn cho Khoản (du_lieu/tra_loi_khoan.xlsx).
- giai_thich: câu trả lời lời thường của Khoản kết luận và của các Khoản liên quan khác (cũng có từ khóa trỏ tới).
- chi_tiet: điểm trong Khoản khớp câu hỏi nhất (trích nguyên văn).
Không có từ khóa nào khớp: nói rõ là chưa chắc, không trả lời như thật.
"""
import re

from .xu_ly_cau import bo_dau, chu_thuong

DIEU_KHONG_HUONG = '23'
DIEU_DUOC_HUONG = ('21', '22')
DIEU_DOI_TUONG = '12'
HOI_PHAI_THAM_GIA = re.compile(r'(co phai|bat buoc|phai mua|phai dong|phai tham gia|duoc tham gia|co duoc mua|'
                               r'co thuoc|thuoc doi tuong|co nam trong)')
# Câu hỏi chi tiết: hỏi Ở ĐÂU / AI, BAO LÂU, CẦN GIẤY TỜ GÌ -> tìm trong các Khoản liên quan đúng Khoản có ý đó
# (dựa vào chữ trong văn bản Luật) và đưa lên đầu câu trả lời. (loại, mẫu câu hỏi, mẫu nội dung Luật, lời dẫn)
HOI_CHI_TIET = [
    ('o_dau', r'\b(o dau|noi nao|cho nao|di dau|co quan nao|ai cap|ai giai quyet|lien he ai)\b',
     r'co quan bao hiem xa hoi|uy ban nhan dan|toa an|nguoi su dung lao dong|co so giao duc',
     'Nơi giải quyết'),
    ('bao_lau', r'\b(bao lau|may ngay|bao nhieu ngay|khi nao|thoi han|trong bao lau|mat bao lau|bao gio)\b',
     r'trong (thoi han )?\d+ ngay|\d+ ngay lam viec|sau \d+ ngay|ke tu ngay|15 ngay dau', 'Thời hạn'),
    ('giay_to', r'\b(giay to gi|can (nhung )?gi|ho so|thu tuc|can mang( theo)? gi|lam the nao|lam sao|lam gi)\b',
     r'(phai co|gom|bao gom|kem theo)[^.;]{0,30}(don de nghi|to khai|giay to)|ho so [^.;]{0,40}(gom|bao gom)|xuat trinh',
     'Cần làm'),
]
# tên cơ quan / nơi giải quyết (mẫu không dấu trong văn bản Luật -> tên đọc cho người dùng)
NOI_GIAI_QUYET = [(r'co quan bao hiem xa hoi', 'cơ quan bảo hiểm xã hội'),
                  (r'toa an', 'Tòa án (khi hòa giải không thành)'),
                  (r'uy ban nhan dan', 'Ủy ban nhân dân xã/phường'),
                  (r'co so giao duc', 'nhà trường'),
                  (r'nguoi su dung lao dong', 'công ty / đơn vị nơi bạn làm việc')]
# chỉ các cụm HỎI (không lấy "nhà nước đóng": người hỏi hay kể "viên chức nhà nước đóng BHYT đầy đủ…")
HOI_MIEN_PHI = re.compile(r'(mien phi|khong phai dong|khong mat tien|co phai (tu )?dong|phai (tu )?dong tien|'
                          r'co phai tra tien|co mat tien)')
# nhóm tham gia (kết luận của luật NẾU–THÌ R01–R11) -> câu trả lời cho "có được miễn phí / có phải đóng không"
TRA_LOI_MIEN_PHI = [
    ('ngân sách nhà nước đóng', 'Không phải tự đóng tiền. Nhóm này do ngân sách nhà nước đóng toàn bộ tiền BHYT '
                                '(Điều 12, Khoản 3 và Điều 13, Khoản 3), nghĩa là được cấp thẻ miễn phí.'),
    ('hỗ trợ', 'Không miễn phí hoàn toàn. Nhóm này được ngân sách nhà nước hỗ trợ một phần tiền đóng, '
               'bạn tự đóng phần còn lại (Điều 12, Khoản 4 và Điều 13, Khoản 3).'),
    ('bảo hiểm xã hội đóng', 'Không phải tự đóng tiền. Cơ quan bảo hiểm xã hội đóng BHYT cho nhóm này '
                             '(Điều 12, Khoản 2 và Điều 13, Khoản 2).'),
    ('cùng đóng', 'Không miễn phí. Công ty đóng 2/3, người lao động đóng 1/3 (trừ vào lương) (Điều 13, Khoản 1).'),
    ('tự đóng', 'Không miễn phí. Nhóm này tự đóng BHYT, đóng theo hộ gia đình thì được giảm từ người thứ hai '
                '(Điều 13, Khoản 4 và Khoản 6).'),
]
CHUA_CHAC = ('Mình chưa chắc câu trả lời: câu hỏi không khớp từ khóa nào trong cơ sở tri thức, các quy định '
             'trên chỉ dựa vào chữ trùng nên có thể chưa đúng ý bạn. Bạn thử hỏi cụ thể hơn nhé.')


def _kd(s: str) -> str:
    return bo_dau(chu_thuong(s))


def _bo_so(s: str) -> str:
    """Bỏ số thứ tự đầu dòng ("4.", "a)") cho dễ đọc."""
    return re.sub(r'^(\d+[a-z]?\.|[a-zđ]\))\s*', '', s.strip())


def cau_lien_quan(noi_dung: str, cum: list[str]) -> str:
    """Dòng (điểm a, b, …) trong Khoản chứa nhiều cụm từ của câu hỏi nhất; trả '' nếu không chắc."""
    dong = [d.strip() for d in noi_dung.split('\n') if d.strip()]
    if not dong:
        return noi_dung.strip()
    cum_kd = {_kd(c) for c in cum if c and len(c) > 1}
    # dòng dẫn "… như sau:" chỉ là câu mở đầu, ưu tiên các điểm bên dưới nó
    diem = [sum(1 for c in cum_kd if c in _kd(d)) - (0.5 if d.endswith(':') and len(dong) > 1 else 0) for d in dong]
    if len(dong) > 1:
        xep = sorted(diem, reverse=True)
        if xep[0] < 1 or xep[0] == xep[1]:
            return ''
    i = max(range(len(dong)), key=lambda j: (diem[j], -j))
    return _bo_so(dong[i])


def _nhom_tham_gia(cau: str, kho):
    from .suy_dien import rut_su_kien, suy_dien
    sk = rut_su_kien(cau, kho)
    if 'doi_tuong' not in sk:
        return None
    return suy_dien(sk, kho)['su_kien'].get('nhom_tham_gia')


def khoan_co_tu_khoa(kq: dict) -> list[str]:
    """Các Khoản trong kết quả mà từ khóa của câu hỏi trỏ tới (điểm từ khóa >= nửa mức cao nhất), theo thứ hạng."""
    dtk = kq.get('diem_tu_khoa', {})
    ds = [r['ma'] for r in kq.get('ket_qua', [])]
    if not kq.get('tu_khoa') or not ds:
        return []
    cao = max(dtk.get(m, 0) for m in ds)
    return [m for m in ds if cao > 0 and dtk.get(m, 0) >= cao / 2]


def khoan_ket_luan(kq: dict):
    ds = khoan_co_tu_khoa(kq)
    return ds[0] if ds else None


def ket_luan(kq: dict, kho, tra_loi_mau: dict | None = None, suy_luan: tuple | None = None) -> dict | None:
    """-> {'tra_loi', 'giai_thich': [(mã, câu)], 'chi_tiet', 'can_cu'} hoặc None nếu không có kết quả.

    suy_luan = (tên mục tiêu, giá trị) khi câu hỏi cần suy diễn NẾU–THÌ; giá trị None nếu còn thiếu thông tin.
    """
    if not kq.get('ket_qua'):
        return None
    ds = [kq['ket_qua'][0]['ma']] if kq.get('theo_dieu') else khoan_co_tu_khoa(kq)
    # Khoản kết luận = Khoản được từ khóa trỏ tới MẠNH NHẤT (cụm chung như "cần giấy tờ gì" không lấn được
    # từ khóa chính như "đổi thẻ"); bằng điểm thì giữ thứ hạng tìm kiếm
    dtk0 = kq.get('diem_tu_khoa', {})
    if ds:
        manh = max(ds, key=lambda m: dtk0.get(m, 0))
        if dtk0.get(manh, 0) >= 1.3 * dtk0.get(ds[0], 0):
            ds.remove(manh); ds.insert(0, manh)
    # có khung câu hỏi thì ưu tiên Khoản thuộc Điều của khung (ví dụ "có được BHYT không" → Điều 21, 22, 23)
    dieu_khung = {d for x in kq.get('khung', []) for d in x['dieu']}
    if dieu_khung:
        ds.sort(key=lambda m: kho.van_ban[m]['dieu'] not in dieu_khung)
    if not ds:
        return {'tra_loi': CHUA_CHAC, 'giai_thich': [], 'chi_tiet': '', 'can_cu': None}
    ma = ds[0]
    k = kho.van_ban[ma]
    cum = [t['doan'] for t in kq.get('tu_khoa', [])] + [t['cach_viet'] for t in kq.get('tu_khoa', [])]
    trich = cau_lien_quan(k['noi_dung'], cum) or _bo_so(k['noi_dung'].split('\n')[0])
    khung = {x['ten'] for x in kq.get('khung', [])}
    cau_kd = _kd(kq.get('cau_chuan_hoa', ''))
    loi = k.get('tra_loi') or trich

    if suy_luan and suy_luan[1] is None:
        ten = suy_luan[0]
        tra_loi = f'Cần thêm thông tin để tính {ten[:1].lower() + ten[1:]}: bạn trả lời câu hỏi ở trên nhé.'
    elif suy_luan:
        tra_loi = f'{suy_luan[0]}: {suy_luan[1]}.'
    elif 'hỏi có được chi trả' in khung and k['dieu'] == DIEU_KHONG_HUONG:
        tra_loi = 'Không. Đây là trường hợp BHYT không chi trả.'
    elif 'hỏi có được chi trả' in khung and k['dieu'] in DIEU_DUOC_HUONG:
        # nói rõ được trả thế nào (lời thường của Khoản), không chỉ "Có"; trái tuyến (22.4) chỉ được trả một phần
        tra_loi = ('Có, nhưng chỉ được trả theo tỷ lệ khi đi khám không đúng nơi đăng ký. ' if ma == '22.4' else 'Có. ') + loi
    elif HOI_MIEN_PHI.search(cau_kd) and (nhom := _nhom_tham_gia(kq.get('cau_chuan_hoa', ''), kho)):
        # hỏi "có được miễn phí / có phải đóng không": suy ra nhóm tham gia từ đối tượng (luật NẾU–THÌ), không đoán theo chữ
        tra_loi = next((t for mau, t in TRA_LOI_MIEN_PHI if mau in nhom), loi)
        if 'mien phi' in cau_kd and tra_loi.startswith('Không phải tự đóng'):
            tra_loi = 'Có, được miễn phí. ' + tra_loi
    elif k['dieu'] == DIEU_DOI_TUONG and HOI_PHAI_THAM_GIA.search(cau_kd):
        tra_loi = 'Có. Đây là đối tượng tham gia BHYT theo Điều 12 (BHYT là bảo hiểm bắt buộc).'
    elif tra_loi_mau:
        tra_loi = tra_loi_mau['dap_an']
    else:
        tra_loi = loi
    giai_thich = [] if tra_loi == loi else [(ma, loi)]

    # hỏi chi tiết (ở đâu, bao lâu, giấy tờ gì): thêm ý trả lời đúng chỗ hỏi, lấy từ Khoản có nội dung đó
    da_dung = {ma}
    if not suy_luan:
        ung_vien = list(dict.fromkeys(ds + [r['ma'] for r in kq['ket_qua']] +
                                      [m for m in kq.get('xep_hang', []) if kho.van_ban[m]['dieu'] == k['dieu']]))
        ung_vien.sort(key=lambda m: -dtk0.get(m, 0))       # ưu tiên Khoản được từ khóa trỏ tới mạnh nhất
        dau = []
        for _loai, mau_hoi, mau_luat, dan in HOI_CHI_TIET:
            if not re.search(mau_hoi, cau_kd):
                continue
            for m in ung_vien:
                v = kho.van_ban[m]
                # chỉ lấy trong Điều của Khoản kết luận; riêng "nơi giải quyết" phải là Khoản có từ khóa trỏ tới
                if v['dieu'] == k['dieu'] and (_loai != 'o_dau' or m in ds):
                    if v.get('tra_loi') and not v.get('bai_bo') and re.search(mau_luat, _kd(v['noi_dung'])):
                        if m not in da_dung or m == ma:
                            noi = ''
                            if _loai == 'o_dau':                      # nêu thẳng tên nơi giải quyết
                                noi = next((ten for mau, ten in NOI_GIAI_QUYET if re.search(mau, _kd(v['noi_dung']))), '')
                                noi = f'**{noi[:1].upper() + noi[1:]}.** ' if noi else ''
                            dau.append(f'**{dan}:** {noi}{v["tra_loi"]} *({ten_ma(m)})*')
                            da_dung.add(m)
                        break
        if dau:
            if (ma, loi) not in giai_thich:
                giai_thich.insert(0, (ma, loi))
            tra_loi = ' '.join(dau) if tra_loi == loi else tra_loi + ' ' + ' '.join(dau)
    # Khoản liên quan để câu trả lời đủ ý: các Khoản được từ khóa trỏ tới mạnh gần bằng Khoản chính
    # (>= 90% điểm từ khóa). Cùng Điều thì lấy tối đa 6 (ví dụ đủ 6 quyền ở Điều 36), khác Điều chỉ xét top 3.
    dtk = kq.get('diem_tu_khoa', {})
    nguong = 0.9 * dtk.get(ma, 0)
    cung_dieu = [m for m in kq.get('xep_hang', []) if m != ma and kho.van_ban[m]['dieu'] == k['dieu']
                 and dtk.get(m, 0) >= nguong > 0][:5]
    khac_dieu = [m for m in ds[1:3] if kho.van_ban[m]['dieu'] != k['dieu'] and dtk.get(m, 0) >= nguong]
    for m in cung_dieu + khac_dieu:
        if m in da_dung:
            continue
        if kho.van_ban[m].get('tra_loi') and not kho.van_ban[m].get('bai_bo'):
            giai_thich.append((m, kho.van_ban[m]['tra_loi']))
    # trích nguyên văn: Khoản kết luận + các Khoản đã dùng để trả lời (tối đa 4), mỗi Khoản trích trọn vẹn
    trich_ma = list(dict.fromkeys([ma] + sorted(da_dung - {ma}) + [m for m, _ in giai_thich]))[:4]
    return {'tra_loi': tra_loi, 'giai_thich': giai_thich, 'chi_tiet': k['noi_dung'].strip(), 'diem_khop': trich,
            'trich': [(m, kho.van_ban[m]['noi_dung'].strip()) for m in trich_ma], 'can_cu': ma}


def ten_ma(ma: str) -> str:
    d, _, kh = ma.partition('.')
    return f'Điều {d}' + (f', Khoản {kh}' if kh and kh != '0' else '')

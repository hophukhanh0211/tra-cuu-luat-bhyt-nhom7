"""Suy diễn lùi (backward chaining) có hỏi lại người dùng – dùng chung hệ luật NẾU–THÌ (neu_thi.xlsx).

Ý tưởng: bắt đầu từ MỤC TIÊU cần chứng minh (ví dụ "quỹ BHYT trả bao nhiêu %"), đi ngược về giả thiết:
  1. Mục tiêu đã biết -> xong.
  2. Lấy các luật có kết luận là mục tiêu, thử lần lượt theo thứ tự trong file.
  3. Với từng giả thiết của luật:
       - đã biết: so sánh giá trị, sai thì bỏ luật này, thử luật sau;
       - chưa biết và là thông tin người dùng mới trả lời được (đối tượng, đúng tuyến…): HỎI người dùng;
       - chưa biết và là thông tin suy ra được (mức hưởng…): coi nó là mục tiêu con, suy diễn lùi tiếp.
  4. Đủ giả thiết -> áp dụng luật, ghi kết luận.
Mỗi lần chỉ hỏi MỘT câu. Người dùng trả lời xong thì chạy lại từ đầu với thêm sự kiện mới,
nên chỉ hỏi đúng những gì còn thiếu (thông tin đã có trong câu hỏi thì không hỏi lại).
"""
from .suy_dien import _gia_thiet, _tach_menh_de, gia_tri_ket_luan, ten_de_doc

# Thông tin hỏi được từ người dùng: thuộc tính -> (câu hỏi, [(giá trị, nhãn hiển thị)])
HOI_DUOC = {
    'doi_tuong': ('Bạn thuộc đối tượng nào?', [
        ('học sinh, sinh viên', '🎓 Học sinh, sinh viên'),
        ('người lao động', '👷 Người lao động (đi làm có hợp đồng)'),
        ('cán bộ, công chức, viên chức', '🏛️ Cán bộ, công chức, viên chức'),
        ('hộ gia đình', '🏠 Tự mua theo hộ gia đình'),
        ('trẻ em dưới 6 tuổi', '👶 Trẻ em dưới 6 tuổi'),
        ('hộ nghèo', '🤝 Người thuộc hộ nghèo'),
        ('hộ cận nghèo', '🤝 Người thuộc hộ cận nghèo'),
        ('người hưởng lương hưu', '👴 Người hưởng lương hưu'),
        ('người có công với cách mạng', '🎖️ Người có công với cách mạng'),
        ('quân đội, công an', '🪖 Quân đội, công an'),
        ('trợ cấp thất nghiệp', '📄 Đang hưởng trợ cấp thất nghiệp'),
    ]),
    'cap_cuu': ('Đây có phải trường hợp cấp cứu không?', [('có', '🚑 Có, cấp cứu'), ('không', 'Không')]),
    'dung_tuyen': ('Bạn khám đúng nơi đăng ký ban đầu (hoặc có giấy chuyển tuyến) không?',
                   [('có', '✅ Đúng tuyến'), ('không', '↗️ Trái tuyến (tự đi khám nơi khác)')]),
    'benh_hiem': ('Bạn có mắc bệnh hiếm hoặc bệnh hiểm nghèo (ung thư, suy thận…) không?',
                  [('có', 'Có'), ('không', 'Không')]),
    'cap_co_so': ('Bạn khám ở cơ sở cấp nào?', [
        ('cấp ban đầu', '🏥 Cấp ban đầu (trạm y tế xã, phòng khám đa khoa)'),
        ('cấp cơ bản', '🏥 Cấp cơ bản (bệnh viện huyện, nhiều bệnh viện tỉnh)'),
        ('cấp chuyên sâu', '🏥 Cấp chuyên sâu (bệnh viện trung ương, bệnh viện tỉnh lớn)'),
    ]),
    'hinh_thuc': ('Bạn điều trị nội trú (nằm viện) hay ngoại trú (khám rồi về)?',
                  [('nội trú', '🛏️ Nội trú (nằm viện)'), ('ngoại trú', '🚶 Ngoại trú')]),
    'lan_dau': ('Đây có phải lần đầu bạn tham gia BHYT không?', [('có', 'Có, lần đầu'), ('không', 'Không, đã tham gia trước đó')]),
}

# Mục tiêu có thể tư vấn: thuộc tính -> tên hiển thị
MUC_TIEU = {
    'duoc_tra': 'Quỹ BHYT trả bao nhiêu % chi phí',
    'muc_dong': 'Phải đóng BHYT bao nhiêu',
    'the_co_gia_tri': 'Thẻ BHYT có giá trị từ khi nào',
    'muc_huong': 'Mức hưởng theo đối tượng',
}


def suy_dien_lui(muc_tieu: str, biet: dict, kho) -> dict:
    """biet: {thuộc tính: giá trị} đã biết (từ câu hỏi + câu trả lời của người dùng).

    Trả về {'trang_thai': 'xong' | 'can_hoi' | 'khong_ket_luan', 'hoi': thuộc tính cần hỏi,
            'biet': sự kiện sau suy diễn, 'chuoi': luật đã áp dụng, 'vet': [(độ sâu, dòng giải thích)]}
    """
    biet = dict(biet)
    chuoi, vet = [], []

    def giai(g: str, sau: int):
        """Chứng minh g. Trả về thuộc tính cần hỏi (nếu phải dừng để hỏi), ngược lại None."""
        if g in biet:
            return None
        luat = [l for l in kho.luat if _tach_menh_de(l['thi'])[0] == g]
        vet.append((sau, f'🎯 Cần biết **{ten_de_doc(g)}** → có {len(luat)} luật kết luận về nó'))
        for l in luat:
            hop = True
            for tt, gt in _gia_thiet(l['neu']):
                if tt not in biet:
                    if tt in HOI_DUOC:
                        vet.append((sau + 1, f'`{l["ma"]}` cần **{ten_de_doc(tt)}** – chưa biết → ❓ hỏi người dùng'))
                        return tt
                    hoi = giai(tt, sau + 1)                    # mục tiêu con
                    if hoi:
                        return hoi
                    if tt not in biet:
                        hop = False
                        break
                if gt != '?' and biet[tt] != gt:
                    hop = False                                # giả thiết sai -> thử luật sau
                    break
            if hop:
                kl, gt = _tach_menh_de(l['thi'])
                biet[kl] = gia_tri_ket_luan(gt, biet)
                chuoi.append({**l, 'ket_luan': f'{kl} = {biet[kl]}'})
                vet.append((sau, f'✅ `{l["ma"]}` NẾU {l["neu"]} → **{ten_de_doc(kl)} = {biet[kl]}** '
                                 f'(Điều {l["can_cu"]})'))
                return None
        vet.append((sau, f'⚠️ Không luật nào kết luận được **{ten_de_doc(g)}** với thông tin hiện có'))
        return None

    hoi = giai(muc_tieu, 0)
    if hoi:
        trang_thai = 'can_hoi'
    elif muc_tieu in biet:
        trang_thai = 'xong'
    else:
        trang_thai = 'khong_ket_luan'
    return {'trang_thai': trang_thai, 'hoi': hoi, 'biet': biet, 'chuoi': chuoi, 'vet': vet}


TU_HOI_TIEN = ('trả bao nhiêu', 'được bao nhiêu', 'hưởng bao nhiêu', 'bao nhiêu phần trăm', 'bao nhiêu %',
               'chi trả', 'được trả', 'thanh toán bao nhiêu', 'mức hưởng', 'hết bao nhiêu', 'mất bao nhiêu')


TU_HOI_DONG = ('đóng bao nhiêu', 'phải đóng', 'cần đóng', 'đóng mấy', 'đóng hết', 'mức đóng', 'tiền đóng',
               'trừ lương', 'bị trừ', 'trừ bao nhiêu', 'nộp bao nhiêu', 'mua bao nhiêu', 'mua hết bao nhiêu')


def chon_muc_tieu(cau_chuan: str, tu_khoa_cau: set, co_so_tien: bool):
    """Đoán người dùng muốn biết gì -> mục tiêu suy diễn lùi (hoặc None nếu không phải câu hỏi quyền lợi)."""
    c = cau_chuan.lower()
    # hỏi tiền phải ĐÓNG (vd "lương 8 triệu thì đóng bao nhiêu") -> mức đóng, kể cả khi câu có số tiền
    if any(t in c for t in TU_HOI_DONG) and not any(t in c for t in TU_HOI_TIEN if t != 'bao nhiêu phần trăm'):
        return 'muc_dong'
    if co_so_tien or tu_khoa_cau & {'mức hưởng', 'khám trái tuyến', 'cùng chi trả'} or any(t in c for t in TU_HOI_TIEN):
        return 'duoc_tra'
    if 'giá trị sử dụng của thẻ' in tu_khoa_cau:
        return 'the_co_gia_tri'
    if 'mức đóng' in tu_khoa_cau:
        return 'muc_dong'
    return None

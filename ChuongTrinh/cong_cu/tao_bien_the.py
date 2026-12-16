"""Tạo bộ câu hỏi đánh giá du_lieu/cau_hoi_danh_gia.xlsx từ cau_hoi.xlsx.

Mỗi câu hỏi mẫu sinh thêm các biến thể (đáp án giữ nguyên):
  goc                câu gốc
  khong_dau          bỏ hết dấu                         "sinh vien co bat buoc ..."
  sai_dau            gõ sai dấu thanh 1–2 chữ            "sinh viến có bắt buộc ..."
  sai_phu_am         nhầm phụ âm s/x, ch/tr, d/gi/r, l/n, c/t, n/ng   "xinh viên có bắc buộc ..."
  go_nham            gõ thiếu / thừa / đảo / nhầm phím bên cạnh       "sinh vien có bắt buộv ..."
  loi_telex          chưa bật bộ gõ, chữ còn ký tự Telex             "sinh vieen cos bawts buoocj ..."
  viet_tat           viết tắt kiểu chat                 "sv có bb tham gia bhyt ko"
  khong_dau_viet_tat vừa không dấu vừa viết tắt          "sv co bb tham gia bhyt ko"
  dong_nghia         thay bằng cách nói thường ngày      "nhà thương" thay "bệnh viện"
Cộng thêm 2 nhóm viết tay:
  doi_cach_hoi       hỏi kiểu đời thường, không dùng chữ trong luật
  ngoai_linh_vuc     câu không liên quan BHYT -> hệ thống phải trả lời "không tìm thấy"

Cách chạy:  python cong_cu/tao_bien_the.py   (chạy lại sẽ ghi đè)
"""
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
from openpyxl import Workbook  # noqa: E402
from tra_cuu.doc_du_lieu import doc_kho  # noqa: E402
from tra_cuu.xu_ly_cau import bo_dau  # noqa: E402

rd = random.Random(7)          # cố định để lần nào chạy cũng ra cùng bộ câu

DAU_THANH = ['̀', '́', '̉', '̃', '̣']   # huyền sắc hỏi ngã nặng
TU_BO_QUA = set('có không được là của và thì cho với các những một này đó khi nào gì bao nhiêu '
                'thế như ai ở tại phải bị đã sẽ đang mà hay hoặc'.split())


def _chon_tu(tu: list[str], so: int = 2) -> list[int]:
    chon = [i for i, w in enumerate(tu)
            if len(re.sub(r'\W', '', w)) >= 3 and w.lower().strip('?,.') not in TU_BO_QUA
            and not any(ch.isdigit() for ch in w)]
    return rd.sample(chon, min(len(chon), so))


def _sua_tung_tu(cau: str, ham, so: int = 2) -> str:
    tu = cau.split()
    for i in _chon_tu(tu, so):
        dau, giua, cuoi = re.match(r'^(\W*)(.*?)(\W*)$', tu[i]).groups()
        tu[i] = dau + ham(giua) + cuoi
    return ' '.join(tu)


# ---------- 1. sai dấu thanh ----------
def doi_dau(tu: str) -> str:
    """Đổi dấu thanh của một chữ: bỏ dấu cũ, đặt dấu mới (hoặc không dấu) vào đúng nguyên âm."""
    d = unicodedata.normalize('NFD', tu)
    co = [i for i, c in enumerate(d) if c in DAU_THANH]
    if co:
        cu = d[co[0]]
        goc = max(i for i in range(co[0]) if not unicodedata.combining(d[i]))   # nguyên âm mang dấu
        d = d[:co[0]] + d[co[0] + 1:]
        moi = rd.choice([x for x in DAU_THANH + [''] if x != cu])
    else:
        vi_tri = [i for i, c in enumerate(d) if c.lower() in 'aeiouy']
        if not vi_tri:
            return tu
        goc, moi = vi_tri[-1], rd.choice(DAU_THANH)
    k = goc + 1
    while k < len(d) and unicodedata.combining(d[k]):          # đặt sau dấu mũ/móc (ê, ơ, ư...)
        k += 1
    return unicodedata.normalize('NFC', d[:k] + moi + d[k:])


# ---------- 2. nhầm phụ âm (lỗi phát âm vùng miền) ----------
PHU_AM_DAU = [('tr', 'ch'), ('ch', 'tr'), ('gi', 'd'), ('d', 'gi'), ('r', 'd'), ('s', 'x'), ('x', 's'),
              ('l', 'n'), ('n', 'l'), ('v', 'd')]
PHU_AM_CUOI = [('nh', 'n'), ('ng', 'n'), ('ch', 't'), ('c', 't'), ('t', 'c'), ('n', 'ng')]


def nham_phu_am(tu: str) -> str:
    thap = tu.lower()
    lua = []
    for a, b in PHU_AM_DAU:
        if thap.startswith(a) and not (a == 'n' and thap.startswith(('ng', 'nh'))):
            lua.append(b + tu[len(a):])
            break
    for a, b in PHU_AM_CUOI:
        if thap.endswith(a) and len(thap) > len(a) + 1:
            lua.append(tu[:-len(a)] + b)
            break
    return rd.choice(lua) if lua else doi_dau(tu)


# ---------- 3. gõ nhầm (thiếu, thừa, đảo, phím bên cạnh) ----------
PHIM_KE = {'a': 'sq', 'b': 'vn', 'c': 'xv', 'd': 'sf', 'e': 'wr', 'g': 'fh', 'h': 'gj', 'i': 'uo', 'k': 'jl',
           'l': 'k', 'm': 'n', 'n': 'bm', 'o': 'ip', 'p': 'o', 'q': 'w', 'r': 'et', 's': 'ad', 't': 'ry',
           'u': 'yi', 'v': 'cb', 'x': 'zc', 'y': 'tu'}


def go_nham(tu: str) -> str:
    if len(tu) < 3:
        return tu
    cach = rd.choice(['thieu', 'thua', 'dao', 'ke'])
    i = rd.randrange(1, len(tu))
    if cach == 'thieu':
        return tu[:i] + tu[i + 1:]
    if cach == 'thua':
        return tu[:i] + tu[i - 1] + tu[i:]
    if cach == 'dao' and i < len(tu) - 1:
        return tu[:i] + tu[i + 1] + tu[i] + tu[i + 2:]
    c = bo_dau(tu[i]).lower()
    if c in PHIM_KE:
        return tu[:i] + rd.choice(PHIM_KE[c]) + tu[i + 1:]
    return tu[:i] + tu[i + 1:]


# ---------- 4. lỗi Telex (bộ gõ chưa bật) ----------
MU_TELEX = {'â': 'aa', 'ă': 'aw', 'ê': 'ee', 'ô': 'oo', 'ơ': 'ow', 'ư': 'uw', 'đ': 'dd'}
DAU_TELEX = {'́': 's', '̀': 'f', '̉': 'r', '̃': 'x', '̣': 'j'}


def viet_telex(tu: str) -> str:
    d = unicodedata.normalize('NFD', tu.lower())
    dau = ''.join(DAU_TELEX[c] for c in d if c in DAU_TELEX)
    d = unicodedata.normalize('NFC', ''.join(c for c in d if c not in DAU_TELEX))
    return ''.join(MU_TELEX.get(c, c) for c in d) + dau


# ---------- 5. viết tắt kiểu chat ----------
VIET_TAT = [('bảo hiểm y tế', 'bhyt'), ('bảo hiểm xã hội', 'bhxh'), ('sinh viên', 'sv'), ('học sinh', 'hs'),
            ('không', 'ko'), ('được', 'dc'), ('bệnh viện', 'bv'), ('bắt buộc', 'bb'),
            ('người lao động', 'nld'), ('bao nhiêu', 'bn'), ('công ty', 'cty'), ('như thế nào', 'ntn'),
            ('nhân viên', 'nv'), ('gì', 'j'), ('người', 'ng'), ('với', 'vs'), ('rồi', 'r'),
            ('khám chữa bệnh', 'kcb'), ('tham gia', 'tg'), ('thế nào', 'ntn')]


def viet_tat(cau: str) -> str:
    c = cau.lower()
    for dai, ngan in VIET_TAT:
        c = re.sub(r'(?<!\w)' + re.escape(dai) + r'(?!\w)', ngan, c)
    return c.rstrip('?').strip()


# ---------- 6. đồng nghĩa (cách nói thường ngày) ----------
DONG_NGHIA = [('bệnh viện', 'nhà thương'), ('tham gia', 'mua'), ('được hưởng', 'được chi trả'),
              ('thẻ bảo hiểm y tế', 'thẻ bảo hiểm'), ('người lao động', 'nhân viên'),
              ('người sử dụng lao động', 'chủ doanh nghiệp'), ('trẻ em', 'em bé'),
              ('khám bệnh, chữa bệnh', 'đi khám'), ('chi phí', 'tiền'), ('mức đóng', 'tiền đóng'),
              ('hết hạn', 'hết hiệu lực'), ('bị mất', 'đánh rơi'), ('làm mất', 'đánh mất'),
              ('nằm viện', 'nằm điều trị'), ('có bắt buộc', 'có cần'), ('cấp lại', 'làm lại'),
              ('thanh toán', 'trả tiền'), ('quỹ bảo hiểm y tế', 'quỹ BHYT'), ('công ty', 'doanh nghiệp'),
              ('sinh con', 'đi đẻ'), ('phẫu thuật', 'mổ'), ('chi trả', 'trả tiền'), ('cấp cứu', 'đi viện gấp'),
              ('người thuộc hộ nghèo', 'nhà nghèo'), ('lương hưu', 'tiền hưu'), ('khám trái tuyến', 'khám vượt tuyến'),
              ('bao lâu', 'mấy ngày'), ('làm thế nào', 'phải làm sao'), ('có được', 'có được phép')]


def dong_nghia(cau: str) -> str:
    c = cau
    for a, b in DONG_NGHIA:
        c = re.sub(re.escape(a), b, c, flags=re.I)
    return c


# ---------- viết tay ----------
DOI_CACH_HOI = [
    ('Con tôi mới 3 tuổi thì có phải mua bảo hiểm không?', '12.3; 13.3'),
    ('Ông bà tôi nhà nghèo thì ai trả tiền BHYT cho?', '12.3'),
    ('Đang đi học đại học thì mua BHYT ở đâu, có được giảm tiền không?', '12.4; 13.3; 17.1'),
    ('Đi làm công ty thì công ty trả bao nhiêu phần trăm tiền BHYT?', '13.1'),
    ('Cả nhà 5 người mua BHYT thì người cuối được giảm bao nhiêu?', '13.6'),
    ('Mới mua BHYT xong thì bao lâu mới dùng được?', '16.3'),
    ('Lỡ làm rách thẻ bảo hiểm thì phải làm gì?', '19'),
    ('Thẻ bảo hiểm ghi sai ngày sinh thì sửa ở đâu?', '19'),
    ('Đi khám có cần mang theo giấy tờ gì không?', '28'),
    ('Cấp cứu ở bệnh viện gần nhất có được BHYT trả tiền không?', '21.1; 22.5; 28.1'),
    ('Tự lên bệnh viện tuyến trên khám mà không có giấy chuyển thì được trả mấy phần trăm?', '22.4'),
    ('Đi an dưỡng ở trung tâm điều dưỡng có được BHYT trả không?', '23'),
    ('Đi làm đẹp, nâng mũi có được bảo hiểm chi trả không?', '23'),
    ('Đeo kính cận có được BHYT trả không?', '23'),
    ('Muốn chuyển chỗ khám ban đầu sang bệnh viện khác thì làm sao?', '26'),
    ('Bệnh viện tuyến dưới không chữa được thì chuyển lên trên như thế nào?', '27'),
    ('Khám ở chỗ không ký hợp đồng BHYT thì có được trả lại tiền không?', '31'),
    ('Cho người khác mượn thẻ bảo hiểm có bị phạt không?', '20.2; 37.2'),
    ('Công ty không đóng BHYT cho nhân viên thì bị xử lý thế nào?', '48a; 48b; 49'),
    ('Công ty đóng BHYT trễ hạn thì sao?', '48a; 49.2'),
    ('Người mua BHYT có những quyền lợi gì?', '36; 21'),
    ('Người có thẻ BHYT phải có trách nhiệm gì?', '37'),
    ('Không đồng ý với cách giải quyết của bảo hiểm thì khiếu nại ở đâu?', '47; 36.6'),
    ('Tiền trong quỹ BHYT lấy từ đâu ra?', '33'),
    ('Bộ đội có phải tự mua bảo hiểm không?', '12.3; 13.3'),
    ('Về hưu rồi thì ai đóng bảo hiểm y tế cho mình?', '12.2; 13.2'),
    ('Bị thất nghiệp thì có còn bảo hiểm y tế không?', '12.2; 13.2'),
    ('BHYT trả cho những khoản nào khi đi khám?', '21'),
    ('Thẻ BHYT có thời hạn bao lâu?', '16'),
    ('Làm thẻ bảo hiểm lần đầu ở đâu?', '17'),
    ('Vợ tôi sắp đẻ thì bảo hiểm có trả tiền không?', '21.1'),
    ('Đi đẻ mổ có được bảo hiểm trả không?', '21.1'),
    ('Ốm phải nằm viện 1 tuần thì bảo hiểm trả bao nhiêu?', '22.1'),
    ('Đi khám mà quên đem thẻ thì có được hưởng bảo hiểm không?', '28.1; 31.2'),
    ('Ở trọ trên thành phố thì đi khám ở đâu để được bảo hiểm?', '22.3'),
    ('Mẹ tôi bị ung thư phải lên Hà Nội điều trị thì bảo hiểm trả bao nhiêu?', '22.4'),
    ('Ông nội tôi là thương binh thì có thẻ bảo hiểm miễn phí không?', '12.3'),
    ('Nhà tôi làm ruộng thì mua bảo hiểm có được nhà nước giúp không?', '12.4'),
    ('Tôi làm tự do không có công ty thì mua bảo hiểm thế nào?', '12.5; 13.4'),
    ('Chồng tôi đi xuất khẩu lao động về thì mua bảo hiểm diện gì?', '12.5'),
    ('Bảo hiểm có trả tiền nhổ răng không?', '21.1; 23.8'),
    ('Đi khám mắt cắt kính có được trả tiền không?', '23.8'),
    ('Đi xét nghiệm máu có được bảo hiểm trả không?', '21.1'),
    ('Nhà tôi mua bảo hiểm cho 4 người thì tổng tiền tính sao?', '13.6'),
    ('Thẻ bảo hiểm hết hạn hôm qua thì hôm nay đi khám được không?', '16.4'),
    ('Có thể khám bảo hiểm bằng ứng dụng trên điện thoại không?', '16.1'),
    ('Tôi bị mất ví có thẻ bảo hiểm bên trong thì làm sao?', '18'),
    ('Bảo hiểm có trả tiền khi đi khám ở phòng khám tư không?', '24; 31.2'),
    ('Tháng này tôi muốn đổi nơi khám thì có được không?', '26.1'),
    ('Bệnh viện bảo hết thuốc bảo hiểm bắt tôi ra ngoài mua thì có đúng không?', '31.3'),
    ('Bị bệnh tim phải mổ thì bảo hiểm trả hết không?', '22.4; 22.1'),
    ('Tôi ở xã đảo đi khám ở tỉnh có được trả đủ không?', '22.4'),
    ('Tôi đóng bảo hiểm đủ 5 năm rồi có được lợi gì không?', '22.1'),
    ('Đi khám bảo hiểm thì mình phải trả thêm bao nhiêu?', '22.1; 37.5'),
    ('Lấy thẻ của em gái đi khám có sao không?', '20.2; 37.2'),
    ('Nghỉ việc rồi thì thẻ bảo hiểm còn xài được không?', '16.4'),
    ('Công ty bắt mình tự đóng hết tiền bảo hiểm có đúng không?', '13.1'),
    ('Tôi làm hợp đồng thời vụ 2 tháng thì công ty có phải đóng bảo hiểm không?', '12.1'),
]

NGOAI_LINH_VUC = [
    'Học phí đại học năm nay là bao nhiêu?', 'Thủ tục đăng ký kết hôn cần những gì?',
    'Làm sao để thi bằng lái xe máy?', 'Giá vàng hôm nay bao nhiêu?',
    'Thời tiết Hà Nội ngày mai thế nào?', 'Cách nấu phở bò ngon?',
    'Đăng ký tạm trú ở đâu?', 'Nộp thuế thu nhập cá nhân như thế nào?',
    'Vượt đèn đỏ bị phạt bao nhiêu tiền?', 'Làm căn cước công dân mất mấy ngày?',
    'Mua nhà trả góp cần điều kiện gì?', 'Bao nhiêu tuổi thì được nghỉ hưu?',
    'Lương tối thiểu vùng năm nay là bao nhiêu?', 'Đi Nhật du học cần chuẩn bị gì?',
    'Cách đổi hộ chiếu hết hạn?', 'Ly hôn thì chia tài sản thế nào?',
    'Đóng học phí trễ có bị đuổi học không?', 'Xin visa đi Mỹ khó không?',
    'Tiền điện tháng này tính thế nào?', 'Đăng ký xe máy mới ở đâu?',
    'Có nên mua bitcoin không?', 'Bảo hiểm xe máy bắt buộc mua ở đâu?',
    'Nghỉ việc thì có được nhận trợ cấp thôi việc không?', 'Làm giấy khai sinh cho con cần gì?',
    'Vay tiền ngân hàng cần thế chấp gì?', 'Mua bảo hiểm nhân thọ loại nào tốt?',
    'Bảo hiểm ô tô có đền khi xe bị ngập không?', 'Cách tính điểm xét tuyển đại học?',
    'Làm hộ chiếu online thế nào?', 'Mức phạt nồng độ cồn khi lái xe?',
    'Điểm chuẩn ngành công nghệ thông tin năm nay?', 'Cách chuyển khoản ngân hàng qua điện thoại?',
    'Mua vé tàu Tết ở đâu?', 'Thủ tục sang tên sổ đỏ?', 'Cách làm bánh mì tại nhà?',
    'Bảo hiểm du lịch đi nước ngoài giá bao nhiêu?', 'Đăng ký thi IELTS ở đâu?',
    'Tuổi nào được đi bầu cử?', 'Lịch nghỉ Tết năm nay mấy ngày?', 'Mua điện thoại trả góp cần gì?',
    'Xin giấy phép kinh doanh quán cà phê?', 'Cách tính thuế khi bán đất?',
    'Đổi bằng lái xe quốc tế thế nào?', 'Học bổng du học Úc cần IELTS bao nhiêu?',
    'Có phải đóng phí bảo trì chung cư không?', 'Cách đăng ký nghĩa vụ quân sự?',
    'Lãi suất gửi tiết kiệm ngân hàng nào cao nhất?', 'Làm sao để giảm cân nhanh?',
    'Mua bảo hiểm cháy nổ cho nhà xưởng ở đâu?', 'Cách viết đơn xin nghỉ học?',
]


def bien_the(cau: str) -> dict:
    return {
        'goc': cau,
        'khong_dau': bo_dau(cau).lower(),
        'sai_dau': _sua_tung_tu(cau, doi_dau),
        'sai_phu_am': _sua_tung_tu(cau, nham_phu_am),
        'go_nham': _sua_tung_tu(cau, go_nham),
        'loi_telex': _sua_tung_tu(cau, viet_telex, 3),
        'viet_tat': viet_tat(cau),
        'khong_dau_viet_tat': bo_dau(viet_tat(cau)),
        'dong_nghia': dong_nghia(cau),
    }


def main():
    kho = doc_kho()
    dong = []   # (cau_hoi, can_cu, loai_cau, stt_goc)
    for c in kho.cau_hoi:
        cc = '; '.join(c['can_cu'])
        da_co = set()
        for loai, cau in bien_the(c['cau_hoi']).items():
            khoa = cau.strip().lower()
            if khoa in da_co:        # biến thể trùng câu đã có (không đổi được gì) thì bỏ
                continue
            da_co.add(khoa)
            dong.append((cau, cc, loai, c['stt']))
    for cau, cc in DOI_CACH_HOI:
        dong.append((cau, cc, 'doi_cach_hoi', ''))
    for cau in NGOAI_LINH_VUC:
        dong.append((cau, '', 'ngoai_linh_vuc', ''))

    wb = Workbook()
    ws = wb.active
    ws.title = 'cau_hoi_danh_gia'
    ws.append(['stt', 'cau_hoi', 'can_cu', 'loai_cau', 'tu_cau_goc'])
    for i, (cau, cc, loai, stt) in enumerate(dong, 1):
        ws.append([i, cau, cc, loai, stt])
    ws.column_dimensions['B'].width = 90
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 20
    ws.freeze_panes = 'A2'
    wb.save(GOC / 'du_lieu' / 'cau_hoi_danh_gia.xlsx')
    print(len(dong), 'câu:', dict(Counter(d[2] for d in dong)))


if __name__ == '__main__':
    main()

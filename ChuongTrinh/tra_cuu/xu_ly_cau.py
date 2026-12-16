"""Tiền xử lý câu hỏi và tìm từ khóa trong câu (có xử lý sai chính tả).

Ý tưởng:
  - Mọi chuỗi được đưa về dạng chuẩn: chữ thường, bỏ dấu câu, tách thành các từ (âm tiết).
  - Một cụm từ khóa "khớp" với câu hỏi theo 3 mức, từ chắc chắn nhất đến kém chắc chắn nhất:
      1. khớp đúng (giữ nguyên dấu tiếng Việt)
      2. khớp không dấu   – chỉ áp dụng cho cụm từ 2 âm tiết trở lên (cụm 1 âm tiết bỏ dấu
                            dễ nhầm, ví dụ "đẻ" và "để" đều thành "de")
      3. khớp gần đúng    – độ giống nhau >= NGUONG_GAN_DUNG, chỉ cho cụm đủ dài
  - Với mức 2 và 3, chỉ "sửa" những chữ KHÔNG có trong từ vựng (tu_vung) – giống cách các phần mềm
    sửa chính tả làm. Chữ đúng chính tả thì giữ nguyên, nhờ vậy tránh nhầm "viện thì" thành
    "viễn thị", "mua bảo hiểm" thành "mã bảo hiểm".
"""
import re
import unicodedata
from difflib import SequenceMatcher

NGUONG_GAN_DUNG = 0.85      # độ giống tối thiểu để coi là cùng một từ khóa
DO_DAI_GAN_DUNG = 8         # cụm ngắn hơn số ký tự này thì không so gần đúng
NGUONG_TUNG_CHU = 0.55      # độ giống tối thiểu của từng chữ trong cụm


def chu_thuong(s: str) -> str:
    """Chữ thường, chuẩn Unicode, bỏ dấu câu, gộp khoảng trắng."""
    s = unicodedata.normalize('NFC', str(s)).lower()
    s = re.sub(r'[^\w\s%]', ' ', s)          # bỏ dấu câu, giữ chữ, số và dấu %
    return re.sub(r'\s+', ' ', s).strip()


def bo_dau(s: str) -> str:
    """'bảo hiểm y tế' -> 'bao hiem y te'"""
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return s.replace('đ', 'd').replace('Đ', 'D')


def tach_tu(s: str) -> list[str]:
    return chu_thuong(s).split()


def _tim_cum(cum: list[str], cau: list[str]) -> int:
    """Vị trí đầu tiên của dãy từ `cum` trong dãy từ `cau`, -1 nếu không có."""
    n = len(cum)
    for i in range(len(cau) - n + 1):
        if cau[i:i + n] == cum:
            return i
    return -1


def _so_chu_sai_dau(cum: list[str], doan: list[str]) -> int:
    """Số chữ mà người dùng CÓ gõ dấu nhưng dấu khác với từ khóa."""
    return sum(1 for a, b in zip(cum, doan) if b != a and b != bo_dau(b))


# Hư từ rất hay gặp, viết không dấu: không sửa chúng thành chữ khác
HU_TU_KHONG_DAU = {'thi', 'la', 'cua', 'va', 'voi', 'nhu', 'nao', 'gi', 'roi', 'cung', 'nhung', 'hay'}
_KD_CUA_TU_VUNG = {}


def _tu_vung_khong_dau(tu_vung) -> set:
    """{bo_dau(chữ)} của từ vựng – tính một lần rồi nhớ lại."""
    k = id(tu_vung)
    if k not in _KD_CUA_TU_VUNG:
        _KD_CUA_TU_VUNG[k] = {bo_dau(t) for t in tu_vung}
    return _KD_CUA_TU_VUNG[k]


def _duoc_sua(cum: list[str], doan: list[str], tu_vung, cau_co_dau: bool = False) -> bool:
    """Có được coi đoạn chữ `doan` là cụm từ khóa `cum` bị gõ sai/không dấu không?

    Xét từng chữ khác nhau:
      - chỉ khác dấu: chấp nhận nếu người dùng gõ không dấu ("bao" ~ "bảo");
        nếu người dùng CÓ gõ dấu và chữ đó là chữ có nghĩa thì không sửa ("thì" ≠ "thị");
        nếu cả câu được gõ có dấu (cau_co_dau) thì chữ không dấu có nghĩa cũng giữ nguyên
        ("tham gia bảo hiểm": "gia" là "gia", không phải "giá").
      - khác cả chữ cái (sai chính tả): chỉ sửa khi chữ đó không phải chữ có thật,
        kể cả khi bỏ dấu ("sin" -> "sinh" được; "mua" -> "mã", "nhan" -> "nằm" không được).
    """
    if tu_vung is None:
        return _so_chu_sai_dau(cum, doan) <= 1
    kd_vung = _tu_vung_khong_dau(tu_vung)
    for a, b in zip(cum, doan):
        if a == b:
            continue
        if bo_dau(a) == bo_dau(b):
            if b in tu_vung and (b != bo_dau(b) or cau_co_dau):
                return False
            if b in HU_TU_KHONG_DAU:          # "thi" gần như luôn là "thì": "vien thi" ≠ "viễn thị"
                return False
            continue
        if b in tu_vung or bo_dau(b) in kd_vung:
            return False
    return True


def ma_am(tu: str) -> str:
    """Mã phát âm của một chữ (đã bỏ dấu) – gộp các phụ âm hay bị nhầm khi nói/gõ:
    đầu: tr→ch, gi/r/v→d, x→s, n→l;  cuối: ng/nh→n, c/ch→t;  y→i.
    Ví dụ: "công ty" và "côn ty" -> "con ti";  "mức" và "mứt" -> "mut".
    Giữ riêng "đ" (nếu chữ có dấu): "đổi" ≠ "rơi" (đ và d/r là hai âm khác nhau)."""
    t = bo_dau(tu)
    if tu[:1] in ('đ', 'Đ'):
        t = 'đ' + t[1:]
    for a, b in (('tr', 'ch'), ('gi', 'd'), ('r', 'd'), ('v', 'd'), ('x', 's')):
        if t.startswith(a):
            t = b + t[len(a):]
            break
    else:
        if t.startswith('n') and not t.startswith(('ng', 'nh')):
            t = 'l' + t[1:]
    for a, b in (('ng', 'n'), ('nh', 'n'), ('ch', 't'), ('c', 't')):
        if t.endswith(a) and len(t) > len(a):
            t = t[:-len(a)] + b
            break
    return t.replace('y', 'i')


def khop(cum_tu: str, cau_tu: list[str], cau_khong_dau: list[str], tu_vung=None):
    """Kiểm tra cụm từ khóa có trong câu không.

    Trả về (kiểu khớp, đoạn chữ trong câu đã khớp) hoặc None.
    kiểu khớp: 'dung' | 'khong_dau' | 'dong_am' | 'gan_dung'
    """
    cum = tach_tu(cum_tu)
    if not cum:
        return None
    # câu được gõ có dấu (đa số chữ có dấu) thì chữ không dấu trong câu là cố ý
    co_dau = sum(t != k for t, k in zip(cau_tu, cau_khong_dau))
    cau_co_dau = co_dau >= 0.4 * max(1, sum(any(c.isalpha() for c in t) for t in cau_tu))
    n = len(cum)
    i = _tim_cum(cum, cau_tu)
    if i >= 0:
        return 'dung', ' '.join(cau_tu[i:i + n])
    if n >= 2:
        cum_kd = [bo_dau(t) for t in cum]
        i = _tim_cum(cum_kd, cau_khong_dau)
        # Chỉ chấp nhận khi người dùng gõ không dấu, hoặc gõ sai dấu ở tối đa 1 chữ.
        # Tránh nhầm hai cụm khác nghĩa nhưng bỏ dấu giống nhau: "viện thì" ≠ "viễn thị".
        if i >= 0 and _duoc_sua(cum, cau_tu[i:i + n], tu_vung, cau_co_dau):
            return 'khong_dau', ' '.join(cau_tu[i:i + n])
        # khớp đồng âm: cùng mã phát âm ("côn ty" ~ "công ty", "hếc hạn" ~ "hết hạn")
        cum_am = [ma_am(t) for t in cum]
        for i in range(len(cau_khong_dau) - n + 1):
            doan = cau_khong_dau[i:i + n]
            # chữ chỉ khác DẤU THANH mà người dùng đã gõ dấu và là chữ có thật thì không đổi
            # ("lạc mất" ≠ "lác mắt", "cho người bệnh" ≠ "chở người bệnh", "viện thì" ≠ "viễn thị");
            # lỗi nhầm phụ âm ("chách nhiệm" ~ "trách nhiệm") vẫn được chấp nhận như cũ
            goc = cau_tu[i:i + n]
            if [ma_am(t) for t in goc] == cum_am and not any(
                    t in HU_TU_KHONG_DAU for a, t in zip(cum_kd, doan) if a != t) and not any(
                    a != b and bo_dau(a) == bo_dau(b) and b != bo_dau(b)
                    and (tu_vung is None or b in tu_vung) for a, b in zip(cum, goc)):
                return 'dong_am', ' '.join(cau_tu[i:i + n])
        chuoi = ' '.join(cum_kd)
        if len(chuoi) >= DO_DAI_GAN_DUNG:
            tot_nhat, vi_tri = 0.0, -1
            for i in range(len(cau_khong_dau) - n + 1):
                doan = cau_khong_dau[i:i + n]
                # từng chữ cũng phải na ná nhau ("sin" ~ "sinh"), tránh "ở bệnh viện" ~ "đổi bệnh viện"
                if any(SequenceMatcher(None, a, b).ratio() < NGUONG_TUNG_CHU for a, b in zip(cum_kd, doan)):
                    continue
                if not _duoc_sua(cum, cau_tu[i:i + n], tu_vung, cau_co_dau):
                    continue
                r = SequenceMatcher(None, chuoi, ' '.join(doan)).ratio()
                if r > tot_nhat:
                    tot_nhat, vi_tri = r, i
            if tot_nhat >= NGUONG_GAN_DUNG:
                return 'gan_dung', ' '.join(cau_tu[vi_tri:vi_tri + n])
    return None


def tim_tu_khoa(cau_hoi: str, tu_dien: dict, tu_vung=None) -> list[dict]:
    """Tìm các từ khóa có trong câu hỏi.

    tu_dien: {tên từ khóa: [danh sách cách viết: chính nó + các cách nói khác]}
    Trả về danh sách {'tu_khoa', 'cach_viet', 'kieu', 'doan'}.
    Cụm dài được ưu tiên: nếu "thẻ bảo hiểm y tế" đã khớp thì không tính thêm "thẻ" ở cùng chỗ.
    """
    cau_tu = tach_tu(cau_hoi)
    cau_kd = [bo_dau(t) for t in cau_tu]
    ung_vien = []
    for ten, cach_viet in tu_dien.items():
        for cv in cach_viet:
            kq = khop(cv, cau_tu, cau_kd, tu_vung)
            if kq:
                ung_vien.append({'tu_khoa': ten, 'cach_viet': cv, 'kieu': kq[0], 'doan': kq[1],
                                 'do_dai': len(tach_tu(cv))})
    # ưu tiên khớp đúng, rồi cụm dài hơn, rồi cụm đứng trước (đọc từ trái sang phải)
    thu_tu = {'dung': 0, 'khong_dau': 1, 'dong_am': 2, 'gan_dung': 3}
    for u in ung_vien:
        i = _tim_cum(tach_tu(u['doan']), cau_tu)
        u['tu'], u['den'] = i, i + len(tach_tu(u['doan']))
    ung_vien.sort(key=lambda x: (thu_tu[x['kieu']], -x['do_dai'], x['tu']))
    ket_qua, da_co, doan_da_dung = [], set(), []
    for u in ung_vien:
        if u['tu_khoa'] in da_co:
            continue
        # bỏ cụm ngắn nằm gọn trong một cụm dài đã khớp (ví dụ "thẻ" trong "thẻ bảo hiểm y tế")
        if any(f' {u["doan"]} ' in f' {d} ' and u['doan'] != d for d in doan_da_dung):
            continue
        ket_qua.append(u)
        da_co.add(u['tu_khoa'])
        doan_da_dung.append(u['doan'])
    for u in ket_qua:
        for k in ('do_dai', 'den'):          # giữ 'tu' = vị trí chữ đầu của đoạn khớp (để tìm ý chính)
            u.pop(k, None)
    return ket_qua


# ======================= Chuẩn hóa câu hỏi (chạy trước khi tìm từ khóa) =======================
# 1) Bung chữ viết tắt kiểu chat; 2) sửa chữ gõ Telex bị lỗi (bộ gõ chưa bật).
VIET_TAT = {
    'ko': 'không', 'k': 'không', 'kh': 'không', 'hok': 'không', 'hong': 'không', 'khg': 'không', 'kg': 'không',
    'dc': 'được', 'đc': 'được', 'đk': 'đăng ký', 'j': 'gì', 
    'z': 'vậy', 'bn': 'bao nhiêu', 'bnhieu': 'bao nhiêu', 'ntn': 'như thế nào', 
    'bh': 'bảo hiểm', 'bhyte': 'bảo hiểm y tế', 'bjo': 'bao giờ', 'r': 'rồi', 'vs': 'với', 'trc': 'trước', 'ng': 'người', 
    'mk': 'mình', 'mik': 'mình', 'mn': 'mọi người', 'cty': 'công ty', 'nv': 'nhân viên',
    'sv': 'sinh viên', 'svien': 'sinh viên', 'sviên': 'sinh viên', 'hs': 'học sinh', 'hssv': 'học sinh sinh viên', 'bv': 'bệnh viện', 'bbv': 'bệnh viện',
    'bhxh': 'bảo hiểm xã hội', 'bh xh': 'bảo hiểm xã hội', 'kcb': 'khám chữa bệnh', 'tg': 'tham gia',
    'bb': 'bắt buộc', 'nld': 'người lao động', 'nsdld': 'người sử dụng lao động', 'tp': 'thành phố',
    'ubnd': 'ủy ban nhân dân', 'cccd': 'căn cước công dân', 'hđ': 'hợp đồng', 'hd': 'hợp đồng',
    'hdld': 'hợp đồng lao động', 'tnld': 'tai nạn lao động', 'ksk': 'khám sức khỏe', 'tyt': 'trạm y tế',
    'bs': 'bác sĩ', 'bsi': 'bác sĩ', 'bhtn': 'bảo hiểm thất nghiệp', 'đt': 'điện thoại', 'dt': 'điện thoại',
    'ak': 'à', 'ah': 'à', 'ạk': 'ạ',
    'nhiu': 'nhiêu', 'mún': 'muốn', 'mun': 'muốn', 'iu': 'yêu', 'wa': 'qua', 'ns': 'nói', 'lm': 'làm',
    'đag': 'đang', 'dag': 'đang', 'ms': 'mới', 'cx': 'cũng', 'cg': 'cũng', 'nhg': 'nhưng', 
}
_TELEX_DAU = {'s': '\u0301', 'f': '\u0300', 'r': '\u0309', 'x': '\u0303', 'j': '\u0323'}
_TELEX_MU = [('uow', 'ươ'), ('aa', 'â'), ('aw', 'ă'), ('ee', 'ê'), ('oo', 'ô'), ('ow', 'ơ'), ('uw', 'ư'), ('dd', 'đ')]
_NGUYEN_AM = 'aăâeêioôơuưy'


def _dat_dau(tu: str, dau: str) -> list[str]:
    """Đặt dấu thanh vào cụm nguyên âm của chữ; trả về các cách đặt có thể (cách hay đúng nhất trước)."""
    vi_tri = [i for i, c in enumerate(tu) if c in _NGUYEN_AM]
    if tu.startswith(('qu', 'gi')) and len(vi_tri) > 1:
        vi_tri = vi_tri[1:]
    if not vi_tri:
        return []
    co_mu = [i for i in vi_tri if tu[i] in 'ăâêôơư']
    if co_mu:
        thu = [co_mu[-1]]
    elif vi_tri[-1] == len(tu) - 1 and len(vi_tri) >= 2:     # kết thúc bằng nguyên âm: "bao" -> "bảo"
        thu = [vi_tri[-2], vi_tri[-1]]
    else:                                                       # có phụ âm cuối: "toan" -> "toán"
        thu = [vi_tri[-1], vi_tri[0]]
    return [unicodedata.normalize('NFC', tu[:i + 1] + dau + tu[i + 1:]) for i in thu]


def sua_telex(tu: str) -> list[str]:
    """'hieemr' -> ['hiểm'], 'dduowcj' -> ['được']. Trả về các ứng viên."""
    goc = tu
    dau = ''
    if len(tu) > 2 and tu[-1] in _TELEX_DAU and any(c in 'aeiouy' for c in tu[:-1]):
        dau, tu = _TELEX_DAU[tu[-1]], tu[:-1]
    for a, b in _TELEX_MU:
        tu = tu.replace(a, b)
    tu = re.sub(r'([uo])w', lambda m: 'ư' if m.group(1) == 'u' else 'ơ', tu)
    if tu == goc and not dau:
        return []
    return _dat_dau(tu, dau) if dau else [tu]


def chuan_hoa_cau(cau_hoi: str, tu_vung=None) -> tuple[str, list[str]]:
    """Trả về (câu đã chuẩn hóa, danh sách thay đổi để hiển thị)."""
    tu = tach_tu(cau_hoi)
    ra, doi = [], []
    for t in tu:
        if t in VIET_TAT and VIET_TAT[t] != t and (tu_vung is None or t not in tu_vung or len(t) <= 3):
            ra.append(VIET_TAT[t])
            doi.append(f'"{t}" → {VIET_TAT[t]} (viết tắt)')
            continue
        if tu_vung is not None and t not in tu_vung and t.isalpha():
            ung = [u for u in sua_telex(t) if u in tu_vung]
            if ung:
                ra.append(ung[0])
                doi.append(f'"{t}" → {ung[0]} (gõ Telex)')
                continue
        ra.append(t)
    return ' '.join(ra), doi

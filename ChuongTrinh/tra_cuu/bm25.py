"""Điểm khớp chữ BM25 giữa câu hỏi và từng Khoản luật.

BM25 (Robertson & Walker 1994; Robertson & Zaragoza 2009) là công thức chấm điểm khớp chữ chuẩn
của truy hồi thông tin:
    BM25(Khoản, câu) = Σ_chữ  IDF(chữ) × f·(k1+1) / (f + k1·(1 − b + b·|Khoản|/độ dài TB))
    IDF(chữ) = ln(1 + (N − n + 0,5)/(n + 0,5))
  f = số lần chữ có trong Khoản, n = số Khoản có chữ, N = tổng số Khoản.
  k1 = 1,2 và b = 0,75 là giá trị mặc định khuyến nghị trong tài liệu – nhóm KHÔNG tự chỉnh.

Tiền xử lý để chịu được lỗi gõ (giống nhau cho câu hỏi và văn bản luật):
  - chữ -> bỏ dấu -> mã phát âm (gộp tr/ch, s/x, d/gi/r/v, n/l, -c/-t, -n/-ng/-nh):
    "mứt" = "mức", "da đình" = "gia đình", "kham benh" = "khám bệnh"
  - "chữ" gồm âm tiết đơn và cặp âm tiết liền nhau (bigram), vì từ tiếng Việt thường có 2 âm tiết
    ("bảo hiểm", "khám bệnh"); cặp âm tiết thay cho bước tách từ (không cần thư viện ngoài)
  - bỏ hư từ (có, không, được, là, gì, bao nhiêu...)
  - mở rộng câu hỏi bằng từ đồng nghĩa tổng quát đời thường -> chữ trong luật (tu_dong_nghia.py)
"""
import math
from collections import Counter

from .xu_ly_cau import bo_dau, ma_am, tach_tu
from .tu_dong_nghia import DONG_NGHIA

K1, B = 1.2, 0.75
# Phản hồi giả (pseudo-relevance feedback, Rocchio 1971): lấy SO_CHU_PRF "chữ" đặc trưng nhất của Khoản
# đứng đầu lần tìm thứ nhất, thêm vào câu hỏi với trọng số PRF_W rồi chấm lại. PRF_W = 0 là tắt.
PRF_W = [0.0]
SO_CHU_PRF = 10

HU_TU = set('có không được là của và thì cho với các những một này đó khi nào gì bao nhiêu thế như '
            'làm sao ai tôi mình bạn em anh chị phải bị ở đâu về theo trong nếu hay hoặc lại đã đang sẽ rồi '
            'mấy vậy ạ nhé hả à ơi thì mà để từ ra vào'.split())
_HU_TU_MA = {ma_am(bo_dau(t)) for t in HU_TU}


def _ma(tu: list[str]) -> list[str]:
    return [ma_am(bo_dau(t)) for t in tu]


def chu_cua(tu: list[str]) -> list[str]:
    """Danh sách "chữ" (âm tiết + cặp âm tiết) đã mã hóa, bỏ hư từ."""
    m = _ma(tu)
    don = [x for x in m if x not in _HU_TU_MA]
    cap = [f'{a}_{b}' for a, b in zip(m, m[1:]) if not (a in _HU_TU_MA and b in _HU_TU_MA)]
    return don + cap


_DONG_NGHIA_MA = [(_ma(tach_tu(a)), tach_tu(b)) for a, b in DONG_NGHIA]


def mo_rong(tu: list[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """Thêm chữ trong luật ứng với cách nói đời thường có trong câu. -> (dãy chữ mới, các cặp đã dùng)"""
    m = _ma(tu)
    them, da_dung = [], []
    for (cum, luat), (a, b) in zip(_DONG_NGHIA_MA, DONG_NGHIA):
        n = len(cum)
        if n == 1:          # 1 âm tiết dễ trùng mã phát âm ("giá" ~ "da") -> phải đúng chữ có dấu
            if a in tu:
                them += luat
                da_dung.append((a, b))
            continue
        if any(m[i:i + n] == cum for i in range(len(m) - n + 1)):
            them += luat
            da_dung.append((a, b))
    return tu + them, da_dung


class ChiMucBM25:
    def __init__(self, kho):
        self.chu = {}                 # mã Khoản -> Counter(chữ)
        for ma, k in kho.van_ban.items():
            if not k['bai_bo']:
                self.chu[ma] = Counter(chu_cua(tach_tu(f"{k['ten_dieu']} {k['noi_dung']}")))
        self.N = len(self.chu)
        self.dai = {ma: sum(c.values()) for ma, c in self.chu.items()}
        self.dai_tb = sum(self.dai.values()) / self.N
        n = Counter(x for c in self.chu.values() for x in c)
        self.idf = {x: math.log(1 + (self.N - v + 0.5) / (v + 0.5)) for x, v in n.items()}

    def _cham(self, hoi: dict) -> dict:
        """hoi: {chữ: trọng số} -> {mã Khoản: điểm BM25}"""
        diem = {}
        for ma, c in self.chu.items():
            s = 0.0
            for x, w in hoi.items():
                f = c.get(x)
                if f:
                    s += w * self.idf[x] * f * (K1 + 1) / (f + K1 * (1 - B + B * self.dai[ma] / self.dai_tb))
            if s:
                diem[ma] = s
        return diem

    def cham(self, tu_cau: list[str]) -> dict:
        """-> {mã Khoản: điểm BM25 đã chia cho điểm cao nhất (0..1)}"""
        hoi = {x: 1.0 for x in chu_cua(tu_cau)}
        diem = self._cham(hoi)
        if PRF_W[0] and diem:
            dau = max(diem, key=diem.get)
            c = self.chu[dau]
            them = sorted((x for x in c if x not in hoi), key=lambda x: -c[x] * self.idf[x])[:SO_CHU_PRF]
            hoi.update({x: PRF_W[0] for x in them})
            diem = self._cham(hoi)
        cao = max(diem.values(), default=0)
        return {ma: s / cao for ma, s in diem.items()} if cao else {}

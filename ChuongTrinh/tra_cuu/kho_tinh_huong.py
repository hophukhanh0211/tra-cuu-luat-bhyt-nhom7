"""Kho tình huống – Suy luận dựa trên tình huống (Case-Based Reasoning, CBR).

Nguồn: Aamodt & Plaza (1994), "Case-Based Reasoning: Foundational Issues, Methodological Variations,
and System Approaches"; ý tưởng hỏi đáp theo câu hỏi mẫu: Burke và cộng sự (1997), FAQ Finder.

Chu trình CBR 4 bước (4R):
  1. Retrieve (tìm lại): tìm k câu hỏi đã biết đáp án giống câu hỏi mới nhất
  2. Reuse   (dùng lại): các câu đó "bỏ phiếu" cho Khoản của chúng, phiếu nặng theo độ giống
  3. Revise  (xem lại):  phiếu chỉ là MỘT phần điểm, cộng cùng mạng ngữ nghĩa và BM25
  4. Retain  (ghi nhớ):  câu hỏi mới có đáp án đúng thì thêm vào kho (kho càng lớn càng giỏi)

Độ giống = cosin giữa hai vectơ TF-IDF của "chữ" (âm tiết + cặp âm tiết, đã đưa về mã phát âm,
giống bm25.py), nên chịu được gõ không dấu, sai dấu, nhầm phụ âm.

Khi ĐÁNH GIÁ phải bỏ khỏi kho chính câu đang chấm và mọi biến thể của nó (cùng "nhóm"),
nếu không thì giống như chép đáp án.
"""
import math
from collections import Counter, defaultdict

from .bm25 import chu_cua
from .xu_ly_cau import tach_tu

SO_LANG_GIENG = 5     # k trong k láng giềng gần nhất
NGUONG_GIONG = 0.0    # chỉ tình huống có độ giống ≥ ngưỡng mới được bỏ phiếu


class KhoTinhHuong:
    def __init__(self, tinh_huong, kho):
        """tinh_huong: [(câu hỏi, [Khoản/Điều đúng], nhóm)]"""
        self.dieu_khoan = defaultdict(list)
        for ma, k in kho.van_ban.items():
            if not k['bai_bo']:
                self.dieu_khoan[k['dieu']].append(ma)
        self.cau, self.nhan, self.nhom, vec = [], [], [], []
        for cau, can_cu, nhom in tinh_huong:
            nhan = self._mo_nhan(can_cu, kho)
            if not nhan:
                continue
            self.cau.append(cau)
            self.nhan.append(nhan)
            self.nhom.append(nhom)
            vec.append(Counter(chu_cua(tach_tu(cau))))
        n = len(vec)
        df = Counter(x for v in vec for x in v)
        self.idf = {x: math.log(n / d) for x, d in df.items()}
        self.vec, self.chi_muc = [], defaultdict(list)
        for i, v in enumerate(vec):
            w = {x: (1 + math.log(f)) * self.idf[x] for x, f in v.items()}
            chuan = math.sqrt(sum(a * a for a in w.values())) or 1.0
            w = {x: a / chuan for x, a in w.items()}
            self.vec.append(w)
            for x in w:
                self.chi_muc[x].append(i)

    def _mo_nhan(self, can_cu, kho):
        """'12.4; 23' -> {'12.4': 0.5, các Khoản của Điều 23: 0.5 chia đều}"""
        nhan = {}
        cc = [c for c in can_cu if c in kho.van_ban or c in self.dieu_khoan]
        for c in cc:
            ds = [c] if c in kho.van_ban else self.dieu_khoan[c]
            for ma in ds:
                nhan[ma] = nhan.get(ma, 0) + 1 / (len(cc) * len(ds))
        return nhan

    def __len__(self):
        return len(self.cau)

    def tim(self, cau_hoi: str, bo_nhom=None, k: int = SO_LANG_GIENG):
        """-> [(độ giống, chỉ số tình huống)] của k tình huống giống nhất (bỏ các tình huống cùng nhóm bo_nhom)"""
        v = Counter(chu_cua(tach_tu(cau_hoi)))
        w = {x: (1 + math.log(f)) * self.idf[x] for x, f in v.items() if x in self.idf}
        chuan = math.sqrt(sum(a * a for a in w.values())) or 1.0
        diem = defaultdict(float)
        for x, a in w.items():
            for i in self.chi_muc[x]:
                diem[i] += a / chuan * self.vec[i][x]
        ung_vien = sorted(((s, i) for i, s in diem.items() if self.nhom[i] != bo_nhom), reverse=True)
        return ung_vien[:k]

    def bo_phieu(self, cau_hoi: str, bo_nhom=None, k: int = SO_LANG_GIENG, nguong: float = None):
        """-> ({Khoản: điểm phiếu}, [(độ giống, câu hỏi mẫu)])  điểm phiếu = Σ độ giống × tỷ lệ nhãn / k"""
        nguong = NGUONG_GIONG if nguong is None else nguong
        gan = [(s, i) for s, i in self.tim(cau_hoi, bo_nhom, k) if s >= nguong]
        phieu = defaultdict(float)
        for s, i in gan:
            for ma, ty_le in self.nhan[i].items():
                phieu[ma] += s * ty_le / k
        return dict(phieu), [(round(s, 2), self.cau[i]) for s, i in gan]

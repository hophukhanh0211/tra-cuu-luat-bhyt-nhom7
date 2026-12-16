"""Mạng ngữ nghĩa của cơ sở tri thức.

Đỉnh:  từ khóa  và  Khoản luật (mã "12.4")
Cung:  từ khóa --nằm ở--> Khoản        (cột nam_o_dieu)
       từ khóa --liên quan-- từ khóa    (cột lien_quan_toi, cung hai chiều)
Lưu bằng danh sách kề (dict), như cách biểu diễn đồ thị trong slide mạng ngữ nghĩa.
"""
from dataclasses import dataclass, field


@dataclass
class MangNguNghia:
    nam_o: dict = field(default_factory=dict)      # từ khóa -> [Khoản]
    lien_quan: dict = field(default_factory=dict)  # từ khóa -> {từ khóa liên quan}
    chinh: dict = field(default_factory=dict)      # từ khóa -> {Khoản gán tay}
    tu_khoa_cua_khoan: dict = field(default_factory=dict)  # Khoản -> [từ khóa]  (chiều ngược)

    def so_dinh(self):
        return len(self.nam_o), len(self.tu_khoa_cua_khoan)

    def so_cung(self):
        a = sum(len(v) for v in self.nam_o.values())
        b = sum(len(v) for v in self.lien_quan.values()) // 2
        return a, b


def dung_mang(kho) -> MangNguNghia:
    m = MangNguNghia()
    for ten, tk in kho.tu_khoa.items():
        m.nam_o[ten] = list(tk['nam_o'])
        m.chinh[ten] = set(tk.get('chinh', ()))
        m.lien_quan.setdefault(ten, set())
        for lq in tk['lien_quan']:
            if lq in kho.tu_khoa and lq != ten:
                m.lien_quan[ten].add(lq)
                m.lien_quan.setdefault(lq, set()).add(ten)   # quan hệ hai chiều
        for ma in tk['nam_o']:
            m.tu_khoa_cua_khoan.setdefault(ma, []).append(ten)
    return m

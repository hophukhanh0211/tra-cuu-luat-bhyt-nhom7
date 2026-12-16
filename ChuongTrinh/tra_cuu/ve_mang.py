"""Vẽ phần mạng ngữ nghĩa đã được kích hoạt cho một câu hỏi (ngôn ngữ DOT của Graphviz).

Vẽ được theo TỪNG BƯỚC của thuật giải để người xem thấy quá trình lan truyền:
  buoc 2: câu hỏi -> các từ khóa tìm thấy (cam, kích hoạt 1)
  buoc 3: + từ khóa liên quan được lan tới (vàng, kích hoạt HE_SO_LAN), cung nét đứt
  buoc 4: + các Khoản nhận điểm (xám), số trên mũi tên = điểm cộng (mức kích hoạt × độ đặc trưng)
  buoc 5: các Khoản được chọn tô xanh đậm kèm thứ hạng
"""
from . import tra_cuu_ngu_nghia as _tn
from .tra_cuu_ngu_nghia import do_dac_trung


def _nhan(s: str) -> str:
    return str(s).replace('"', "'")


def _ten(kho, ma: str) -> str:
    k = kho.van_ban[ma]
    return f'Điều {k["dieu"]}' + (f' Khoản {k["khoan"]}' if k['khoan'] != '0' else '')


KIEU_KHOP = {'dung': 'khớp đúng', 'khong_dau': 'khớp không dấu', 'dong_am': 'khớp đồng âm', 'gan_dung': 'khớp gần đúng'}


MOI = ', penwidth=3, color="#E63946"'      # viền đỏ: đỉnh vừa được kích hoạt ở bước đang xem


def ve(ket_qua: dict, kho, mang, buoc: int = 5, so_ung_vien: int = 6, toi_da_lien_quan: int = 6) -> str:
    kich_hoat = ket_qua.get('kich_hoat', {})
    if not kich_hoat:
        return ''
    top = [r['ma'] for r in ket_qua.get('ket_qua', [])]
    xep = ket_qua.get('xep_hang', top)
    ung_vien = list(dict.fromkeys(top + xep[:so_ung_vien]))      # Khoản được vẽ ở bước 4–5
    dong = ['digraph G {', 'rankdir=LR; bgcolor="transparent"; nodesep=0.3; ranksep=0.9; compound=true;',
            'node [shape=box, style="rounded,filled", fontname="Arial", fontsize=11, color="#BBBBBB", penwidth=1];',
            'edge [color="#999999", fontname="Arial", fontsize=9, arrowsize=0.7];']

    # Nút câu hỏi
    cau = ket_qua.get('cau_chuan_hoa') or ket_qua.get('cau_hoi', '')
    cau = cau if len(cau) <= 45 else cau[:42] + '…'
    dong.append(f'"cau" [label="❓ Câu hỏi\\n{_nhan(cau)}", shape=oval, fillcolor="#E9ECEF", fontsize=12'
                f'{MOI if buoc <= 1 else ""}];')

    truc_tiep = [t for t, (m, _) in kich_hoat.items() if m >= 1]
    tk_info = {t['tu_khoa']: t for t in ket_qua.get('tu_khoa', [])}
    # từ khóa liên quan: ưu tiên cái nối tới nhiều Khoản ứng viên
    lien_quan = [t for t, (m, _) in kich_hoat.items() if m < 1]
    if buoc >= 4:
        lien_quan = [t for t in lien_quan if any(ma in ung_vien for ma in mang.nam_o.get(t, ()))]
    lien_quan = sorted(lien_quan, key=lambda t: -sum(ma in ung_vien for ma in mang.nam_o.get(t, ())))
    lien_quan = lien_quan[:(toi_da_lien_quan if buoc == 3 else 4)] if buoc >= 3 else []   # bước 4–5: bớt rối
    dac_trung = ket_qua.get('dac_trung', {})

    # Lớp 1: từ khóa có trong câu
    dong.append('subgraph cluster_tk { label="Lớp 1 · Từ khóa trong câu"; style="rounded,dashed"; '
                'color="#E76F51"; fontcolor="#E76F51"; fontname="Arial"; fontsize=10;')
    for t in truc_tiep:
        dt = dac_trung.get(t, do_dac_trung(len(mang.nam_o.get(t, ()))))
        dong.append(f'"tk:{_nhan(t)}" [label="🔑 {_nhan(t)}\\nkích hoạt 1 · đặc trưng {dt:.2f}", fillcolor="#F4A261"'
                    f'{MOI if buoc == 2 else ""}];')
    dong.append('}')
    # Lớp 2: từ khóa liên quan được lan tới
    if lien_quan:
        dong.append('subgraph cluster_lq { label="Lớp 2 · Lan truyền sang từ khóa liên quan"; style="rounded,dashed"; '
                    'color="#E9C46A"; fontcolor="#B08900"; fontname="Arial"; fontsize=10;')
        for t in lien_quan:
            muc, _ = kich_hoat[t]
            dong.append(f'"tk:{_nhan(t)}" [label="{_nhan(t)}\\nkích hoạt {muc:g}", fillcolor="#FFE8A3"'
                        f'{MOI if buoc == 3 else ""}];')
        dong.append('}')
    for t in truc_tiep:
        info = tk_info.get(t, {})
        nhan = f'{KIEU_KHOP.get(info.get("kieu"), "")}\\n\\"{_nhan(info.get("doan", ""))}\\"'
        dong.append(f'"cau" -> "tk:{_nhan(t)}" [label="{nhan}", color="#E76F51", penwidth=1.5];')
    for t in lien_quan:
        tu_dau = kich_hoat[t][1]
        if tu_dau in truc_tiep:
            dong.append(f'"tk:{_nhan(tu_dau)}" -> "tk:{_nhan(t)}" [label="liên quan", style=dashed, color="#E9C46A"];')

    if buoc >= 4:
        diem = ket_qua.get('tat_ca_diem', {})
        dong.append('subgraph cluster_k { label="Lớp 3 · Điều / Khoản trong Luật"; style="rounded,dashed"; '
                    'color="#2A9D8F"; fontcolor="#2A9D8F"; fontname="Arial"; fontsize=10;')
        for ma in ung_vien:
            k = kho.van_ban[ma]
            if buoc >= 5 and ma in top:
                hang = top.index(ma) + 1
                huy = ['🥇', '🥈', '🥉'][hang - 1] if hang <= 3 else f'#{hang}'
                dong.append(f'"k:{ma}" [label="{huy} {_ten(kho, ma)}\\n{_nhan(k["ten_dieu"][:38])}\\n'
                            f'tổng {diem.get(ma, 0):.2f} điểm", fillcolor="#2A9D8F", fontcolor="white", shape=note'
                            f'{MOI if buoc == 5 else ""}];')
            else:
                dong.append(f'"k:{ma}" [label="{_ten(kho, ma)}\\n{_nhan(k["ten_dieu"][:38])}\\n'
                            f'{diem.get(ma, 0):.2f} điểm", fillcolor="#DDE5E8", shape=note'
                            f'{MOI if buoc == 4 else ""}];')
        dong.append('}')
        for t in truc_tiep + lien_quan:
            muc = kich_hoat[t][0]
            cong = muc * dac_trung.get(t, do_dac_trung(len(mang.nam_o.get(t, ()))))
            chinh = mang.chinh.get(t) or set()
            for ma in mang.nam_o.get(t, ()):
                if ma in ung_vien:
                    phu = bool(chinh) and ma not in chinh      # Khoản máy tự dò -> điểm thấp, nét chấm
                    c = cong * (_tn.HE_SO_PHU if phu else 1.0)
                    if c < 0.005:                              # điểm cộng quá nhỏ -> không vẽ cho đỡ rối
                        continue
                    if buoc >= 5 and ma in top:
                        kieu = 'style=bold, color="#2A9D8F", penwidth=2'
                    else:
                        kieu = 'style=dotted' if phu else 'style=solid'
                    dong.append(f'"tk:{_nhan(t)}" -> "k:{ma}" [label="+{c:.2f}", {kieu}];')
    dong.append('}')
    return '\n'.join(dong)

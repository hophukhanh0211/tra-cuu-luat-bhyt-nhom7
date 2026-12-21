"""Trang web tra cứu Luật Bảo hiểm y tế.

Chạy:  streamlit run app.py
"""
import html
import re
import os
import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

from dotenv import load_dotenv
import google.generativeai as genai
from sentence_transformers import SentenceTransformer

from tra_cuu import tim_kiem_thuong
from tra_cuu.doc_du_lieu import doc_kho, tach_ds
from tra_cuu.dan_chieu import dan_chieu
from tra_cuu.ket_luan import ket_luan, khoan_ket_luan
from tra_cuu.hoi_thoai import (tinh_muc_dong, dinh_dang_tien, doc_duoc, doc_so_tien, loai_bao_hiem_khac, mo_ho, tach_cau_hoi,
                               them_ngu_canh,
                               tinh_tien)
from tra_cuu.mang_ngu_nghia import dung_mang
from tra_cuu.suy_dien import _gia_thiet, rut_su_kien, suy_dien, ten_de_doc
from tra_cuu.suy_dien_lui import HOI_DUOC, MUC_TIEU, chon_muc_tieu, suy_dien_lui
from tra_cuu.tra_cuu_ngu_nghia import HE_SO_LAN, da_hieu_la, tra_cuu
from tra_cuu.tra_cuu_quy_dinh import tim_so_dieu, tra_theo_dieu, tra_theo_tu_khoa
from tra_cuu.tra_loi_ngan import tra_loi_ngan
from tra_cuu.ve_mang import KIEU_KHOP, ve
from tra_cuu.xu_ly_cau import tach_tu
from tra_cuu.llm import search_kb, get_kb_article, generate_answer

load_dotenv()
LLM_TOKEN = os.getenv('LLM_TOKEN')
LLM_MODEL = os.getenv('LLM_MODEL')
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL')
KB_PATH = rf"{Path(__file__).resolve().parent}\embedding\data\embeddings_data.pkl"
with open(KB_PATH, 'rb') as _f:
    knowledge_base = pickle.load(_f)
model = SentenceTransformer(EMBEDDING_MODEL)

genai.configure(api_key=LLM_TOKEN)
llm = genai.GenerativeModel(LLM_MODEL)

GOC = Path(__file__).resolve().parent
st.set_page_config(page_title='Tra cứu Luật Bảo hiểm y tế', page_icon='⚖️', layout='wide')

st.markdown('''<style>
.bang-hieu {background: linear-gradient(90deg, #264653 0%, #2A9D8F 60%, #8AB17D 100%); color: white;
            padding: 18px 24px; border-radius: 14px; margin-bottom: 10px;}
.bang-hieu h1 {color: white; margin: 0; font-size: 1.9rem;}
.bang-hieu p {margin: 4px 0 0 0; opacity: .9;}
.the {border: 1px solid #E3E8EA; border-radius: 12px; padding: 12px 16px; margin-bottom: 8px; background: #FAFCFC;}
.the-xanh {border-left: 6px solid #2A9D8F;}
.the-xam {border-left: 6px solid #ADB5BD;}
.the-do {border-left: 6px solid #E63946;}
.nho {font-size: .85rem; color: #6C757D;}
mark {background: #FFE8A3; padding: 0 2px; border-radius: 3px;}
div[data-testid="stMetricValue"] {font-size: 1.6rem;}
</style>''', unsafe_allow_html=True)


@st.cache_resource
def tai_du_lieu():
    kho = doc_kho()
    return kho, dung_mang(kho)


@st.cache_data
def doc_ket_qua_danh_gia():
    """Bảng kết quả đánh giá (cong_cu/cham_diem.py) và đáp án mẫu của bộ câu đánh giá."""
    from openpyxl import load_workbook
    tong, dap_an = {}, {}
    for bo, ten in (('dev', 'ket_qua_danh_gia.xlsx'), ('test', 'ket_qua_test.xlsx')):
        f = GOC / 'du_lieu' / ten
        if f.exists():
            wb = load_workbook(f, read_only=True)
            hang = list(wb['tong_hop'].iter_rows(values_only=True))
            tong[bo] = pd.DataFrame(hang[1:], columns=hang[0])
    for ten in ('cau_hoi_danh_gia.xlsx', 'cau_hoi_dev_2.xlsx', 'cau_hoi_dev_3.xlsx', 'cau_hoi_test.xlsx'):
        f = GOC / 'du_lieu' / ten
        if f.exists():
            ws = load_workbook(f, read_only=True).active
            hang = list(ws.iter_rows(values_only=True))
            cot = hang[0]
            for r in hang[1:]:
                d = dict(zip(cot, r))
                if d.get('cau_hoi'):
                    dap_an[_khoa(d['cau_hoi'])] = tach_ds(d.get('can_cu'))
    return tong, dap_an


def _khoa(cau: str) -> str:
    return ' '.join(tach_tu(str(cau)))


kho, mang = tai_du_lieu()
TONG_DG, DAP_AN = doc_ket_qua_danh_gia()
for k, v in {'lich_su': [], 'tl': {}, 'chon': {}, 'bo_nc': set(), 'cau': st.query_params.get('q', '')}.items():
    st.session_state.setdefault(k, v)

# Kịch bản demo: (nhãn, câu hỏi, điều muốn khoe)
KICH_BAN = [
    ('① 🔤 Không dấu + viết tắt', 'ng thuoc ho ngheo co dc nha nuoc dong bhyt ko', 'Gõ không dấu, viết tắt vẫn hiểu'),
    ('② ⌨️ Gõ Telex lỗi', 'Công ty ddongs bao nhiêu phần baor hieemr y tế cho nhân viên?', 'Tự sửa chữ gõ Telex'),
    ('③ 🗣️ Nhầm phụ âm', 'Hộ da đình tham gia bảo hiểm y tế đóng theo mứt nào?', 'Khớp đồng âm: da đình ~ gia đình, mứt ~ mức'),
    ('④ 💬 Câu đời thường', 'Đi làm đẹp, nâng mũi có được bảo hiểm chi trả không?', 'Hiểu "nâng mũi" = phẫu thuật thẩm mỹ'),
    ('⑤ 🧮 Hỏi tiền cụ thể', 'sv kham trai tuyen o benh vien tinh, nam vien het 10 trieu thi bhyt tra bn',
     'Suy diễn + tính ra số tiền'),
    ('⑥ 🧩 Thiếu thông tin', 'Tôi đi khám thì được bảo hiểm trả bao nhiêu?', 'Hệ thống hỏi ngược lại (suy diễn lùi)'),
    ('⑦ 🔁 Ngữ cảnh 1/2', 'Sinh viên có bắt buộc tham gia bảo hiểm y tế không?', 'Câu đầu tiên'),
    ('⑧ 🔁 Ngữ cảnh 2/2', 'Thế đóng bao nhiêu?', 'Hiểu "thế" là đang nói về sinh viên'),
    ('⑨ 🤔 Câu mơ hồ', 'Khám sức khỏe để xin việc có được bảo hiểm y tế trả không?', 'Hai hướng gần bằng điểm → hỏi lại người dùng'),
    ('⑩ 🚫 Ngoài lĩnh vực', 'Bảo hiểm xe máy bắt buộc mua ở đâu?', 'Từ chối lịch sự'),
    ('⑪ 🌤️ Không liên quan', 'Giá vàng hôm nay bao nhiêu?', 'Từ chối lịch sự'),
    ('⑫ ❓ Gõ bừa', 'asdfgh jkl qwerty', 'Không đọc được → xin gõ lại'),
]
GOI_Y = ['Sinh viên có phải mua bảo hiểm y tế không?', 'Thẻ BHYT hết hạn có đi khám được không?',
         'Khám trái tuyến được hưởng bao nhiêu?']


def dat_cau(c: str):
    st.session_state.cau = c


def ten_khoan(ma: str) -> str:
    k = kho.van_ban[ma]
    return f'Điều {k["dieu"]}' + (f', Khoản {k["khoan"]}' if k['khoan'] != '0' else '')


def to_dam(noi_dung: str, cum: list[str]) -> str:
    """Hiển thị nội dung Khoản, tô đậm các cụm từ đã khớp."""
    s = html.escape(noi_dung)
    for c in sorted({c for c in cum if c}, key=len, reverse=True):
        s = re.sub(f'({re.escape(html.escape(c))})', r'<mark>\1</mark>', s, flags=re.IGNORECASE)
    return s.replace('\n', '<br>')


def hien_khoan(ma: str, cum: list[str], mo: bool, tieu_de: str = ''):
    k = kho.van_ban[ma]
    with st.expander(tieu_de or f'{ten_khoan(ma)} – {k["ten_dieu"]}', expanded=mo):
        st.caption(f'Chương {k["chuong"]}. {k["ten_chuong"]}')
        st.markdown(f'<div style="line-height:1.6">{to_dam(k["noi_dung"], cum)}</div>', unsafe_allow_html=True)
        hien_dan_chieu(ma, cum)


def hien_dan_chieu(ma: str, cum: list[str]):
    """Khoản đang xem nhắc tới Khoản khác ("khoản 6 và khoản 7 Điều 12") -> cho xem luôn nội dung các Khoản đó."""
    ds = dan_chieu(ma, kho)
    if not ds:
        return
    st.markdown('**📎 Khoản này nhắc tới** (bấm để xem):')
    cot = st.columns(min(4, len(ds)))
    for i, m in enumerate(ds):
        v = kho.van_ban[m]
        with cot[i % len(cot)].popover(ten_khoan(m), use_container_width=True):
            st.markdown(f'**{ten_khoan(m)} – {v["ten_dieu"]}**')
            if v.get('tra_loi'):
                st.info(f'💬 Hiểu đơn giản: {v["tra_loi"]}')
            st.markdown(f'<div style="line-height:1.6">{to_dam(v["noi_dung"], cum)}</div>', unsafe_allow_html=True)


def trung(ma: str, can_cu: list[str]) -> bool:
    return any(ma == c or ('.' not in c and ma.split('.')[0] == c) for c in can_cu)


# ---------------- So sánh với Ctrl+F ----------------
def cham(cau: str, nhom: list[str]) -> dict:
    """Chấm hệ thống và Ctrl+F nếu câu có trong bộ đánh giá."""
    thuong = tim_kiem_thuong.tra_cuu(cau, kho)[:3]
    can_cu = DAP_AN.get(_khoa(cau))

    def dung(ds):
        if can_cu is None:
            return None
        return (not ds) if not can_cu else any(trung(m, can_cu) for m in ds[:3])

    return {'nhom': nhom, 'thuong': thuong, 'can_cu': can_cu, 'co': can_cu is not None,
            'nhom_dung': dung(nhom), 'thuong_dung': dung(thuong)}


def hien_so_sanh(ss: dict, tu_choi: str = ''):
    if ss['co']:
        st.caption('Đáp án đúng: ' + (', '.join(ss['can_cu']) if ss['can_cu'] else 'không có (phải từ chối)'))
    a, b = st.columns(2)
    for cot, ten, ds, d, mau in ((a, '🧠 Hệ thống', ss['nhom'], ss['nhom_dung'], 'the-xanh'),
                                 (b, '🔎 Ctrl+F (đếm chữ trùng)', ss['thuong'], ss['thuong_dung'], 'the-xam')):
        dau = '' if d is None else (' ✅ đúng' if d else ' ❌ sai')
        if ds:
            noi = ''.join(f'<li><b>{ten_khoan(m)}</b> – {html.escape(kho.van_ban[m]["ten_dieu"])}</li>' for m in ds[:3])
        elif cot is a and tu_choi:
            noi = f'<li>🙏 {html.escape(tu_choi)}</li>'
        else:
            noi = '<li>Không tìm thấy kết quả nào</li>'
        cot.markdown(f'<div class="the {mau}"><b>{ten}</b>{dau}<ol style="margin:6px 0 0 0">{noi}</ol></div>',
                     unsafe_allow_html=True)


def ket_qua_lich_su(ss: dict) -> tuple:
    return ss['co'], ss['nhom_dung'], ss['thuong_dung']


def ghi_lich_su(cau: str, su_kien: dict, ket_qua: tuple):
    ls = st.session_state.lich_su
    cu = next((x for x in reversed(ls[-10:]) if x['cau'] == cau), None)    # lượt nhiều câu chạy lại: không đếm trùng
    if cu is None:
        ls.append({'cau': cau, 'su_kien': su_kien, 'co_dap_an': ket_qua[0], 'nhom': ket_qua[1], 'thuong': ket_qua[2]})
    else:
        cu.update(su_kien=su_kien, co_dap_an=ket_qua[0], nhom=ket_qua[1], thuong=ket_qua[2])


def tu_choi_lich_su(loai: str, cau: str, ten_bh: str = '', so: int = 0):
    if loai == 'khong_doc_duoc':
        tb = 'Xin lỗi, mình chưa đọc được câu hỏi này 😅. Bạn gõ lại rõ hơn giúp mình nhé.'
    elif ten_bh:
        tb = (f'Xin lỗi, hệ thống chỉ tra cứu **Luật Bảo hiểm y tế**. Câu hỏi về *{ten_bh}* thuộc loại '
              'bảo hiểm khác nên mình không trả lời được 🙏.')
    else:
        tb = ('Xin lỗi, câu hỏi này có vẻ không thuộc **Luật Bảo hiểm y tế** nên mình không trả lời được 🙏. '
              'Hệ thống chỉ trả lời theo đúng nội dung của Luật, không đoán bừa.')
    st.warning(tb)
    st.write('Bạn có thể thử hỏi:')
    cot = st.columns(len(GOI_Y))
    for i, g in enumerate(GOI_Y):
        cot[i].button(g, key=f'gy{so}_{i}', on_click=dat_cau, args=(g,), use_container_width=True)
    ghi_lich_su(cau, {}, ket_qua_lich_su(cham(cau, [])))


# ---------------- Suy diễn lùi: hệ thống hỏi ngược lại ----------------
def _nho(x: str) -> str:
    return x[:1].lower() + x[1:]


def giai_thich_luat(chuoi: list, biet: dict):
    """Viết các luật NẾU–THÌ đã dùng bằng lời thường: 'Vì đối tượng là sinh viên → mức hưởng 80%'."""
    for l in chuoi:
        kl, gt = l['ket_luan'].split(' = ', 1)
        dk = ' và '.join(f'{_nho(ten_de_doc(tt))} là **{biet.get(tt, "") if v == "?" else v}**'
                         for tt, v in _gia_thiet(l['neu']))
        st.markdown(f'- Vì {dk} → {_nho(ten_de_doc(kl))}: **{biet.get(kl, gt)}** *(Điều {l["can_cu"]})*')


def phong_van(khoa: str, muc_tieu: str, biet_dau: dict, so_tien=None, nguon: dict = None, gon: bool = False):
    """Giao diện hỏi – đáp. khoa: tên để lưu câu trả lời trong phiên; biet_dau: sự kiện đã biết từ câu hỏi."""
    tra_loi = st.session_state.tl.setdefault(khoa, {})
    biet = {**biet_dau, **tra_loi}
    kq = suy_dien_lui(muc_tieu, biet, kho)

    if not gon:
        st.markdown(f'**Mục tiêu cần chứng minh:** {MUC_TIEU[muc_tieu]}')
    if biet_dau and not gon:
        st.markdown('**Đã biết từ câu hỏi:** ' + ', '.join(
            f'{ten_de_doc(a)} = *{v}*' + (f' (từ "{nguon[a]}")' if nguon and a in nguon else '')
            for a, v in biet_dau.items()))
    for a, v in tra_loi.items():                                  # lịch sử hỏi – đáp
        with st.chat_message('assistant', avatar='🤖'):
            st.write(HOI_DUOC[a][0])
        with st.chat_message('user', avatar='🙂'):
            st.write(dict(HOI_DUOC[a][1]).get(v, v))

    if kq['trang_thai'] == 'can_hoi':
        hoi, lua_chon = HOI_DUOC[kq['hoi']]
        with st.chat_message('assistant', avatar='🤖'):
            st.write(f'**{hoi}**')
            cot = st.columns(min(3, len(lua_chon)))
            for i, (gt, nhan) in enumerate(lua_chon):
                if cot[i % len(cot)].button(nhan, key=f'{khoa}|{kq["hoi"]}|{gt}', use_container_width=True):
                    tra_loi[kq['hoi']] = gt
                    st.rerun()
    elif kq['trang_thai'] == 'xong':
        gt = kq['biet'][muc_tieu]
        if not gon:
            st.success(f'### {MUC_TIEU[muc_tieu]}: {gt}')
        if muc_tieu == 'muc_dong':
            nhom = kq['biet'].get('nhom_tham_gia', '')
            luong = None
            if 'cùng đóng' in nhom:
                luong = st.number_input('💵 Tiền lương tháng đóng BHYT (đồng)', min_value=0, step=500_000,
                                        value=int(so_tien or 10_000_000), key=f'{khoa}|luong')
            kq['tien'] = tinh_muc_dong(nhom, luong)
            for d in kq['tien']:
                st.markdown(f'- {d}')
            if kq['tien']:
                st.caption('Luật chỉ ghi "tối đa 6%"; tỷ lệ 4,5% đang áp dụng do Chính phủ quy định '
                           '(Nghị định 146/2018/NĐ-CP, Điều 7). Lương cơ sở 2.340.000 đ (Nghị định 73/2024/NĐ-CP).')
        if muc_tieu == 'duoc_tra':
            chi_phi = st.number_input('💵 Tổng chi phí khám chữa bệnh (đồng)', min_value=0, step=500_000,
                                      value=int(so_tien or 10_000_000), key=f'{khoa}|tien')
            tien = tinh_tien(chi_phi, gt)
            if tien and chi_phi:
                thap, cao = tien
                a, b = st.columns(2)
                if thap == cao:
                    a.metric('BHYT trả', dinh_dang_tien(thap))
                    b.metric('Bạn tự trả', dinh_dang_tien(chi_phi - thap))
                    st.progress(min(1.0, thap / chi_phi), text=f'BHYT trả {thap / chi_phi:.0%} chi phí')
                else:
                    a.metric('BHYT trả', f'{dinh_dang_tien(thap)} – {dinh_dang_tien(cao)}')
                    b.metric('Bạn tự trả', f'{dinh_dang_tien(chi_phi - cao)} – {dinh_dang_tien(chi_phi - thap)}')
                st.caption('Ước tính theo tỷ lệ trong Luật. Thực tế còn phụ thuộc danh mục thuốc, giá dịch vụ '
                           'và mức trần thanh toán.')
    else:
        st.warning('Với các thông tin đã có, hệ luật hiện tại chưa kết luận được. Bạn xem các quy định liên quan.')

    if kq['trang_thai'] == 'xong' and kq['chuoi']:
        st.markdown('**Cách tính:**')
        giai_thich_luat(kq['chuoi'], kq['biet'])
    if tra_loi and st.button('↺ Trả lời lại từ đầu', key=f'{khoa}|lai'):
        st.session_state.tl[khoa] = {}
        st.rerun()
    return kq


# ---------------- Tab "Quy trình xử lý" ----------------
def quy_trinh(kq: dict, cau: str, cau_tra: str, muon, sd, muc_tieu, biet: dict, ss: dict):
    so = [0]

    def buoc(ten: str):
        so[0] += 1
        st.markdown(f'#### Bước {so[0]}. {ten}')

    buoc('Chuẩn hóa câu hỏi')
    st.write(f'Câu gốc: *{cau}*')
    if muon:
        st.write(f'Mượn ngữ cảnh câu trước ({muon}): *{cau_tra}*')
    st.write(f'Sau chuẩn hóa: **{kq.get("cau_chuan_hoa", cau_tra)}**')
    sua = da_hieu_la(kq)
    if sua:
        st.write('Đã tự sửa: ' + ' · '.join(sua))

    if kq.get('theo_dieu'):
        buoc('Tra thẳng theo số Điều')
        st.write('Câu có ghi số Điều/Khoản nên lấy thẳng Khoản đó, không cần lan truyền.')
    else:
        buoc('Tìm từ khóa trong câu')
        dac_trung = kq.get('dac_trung', {})
        if kq['tu_khoa']:
            st.dataframe(pd.DataFrame([{
                'Đoạn trong câu': t['doan'], 'Từ khóa': t['tu_khoa'], 'Kiểu khớp': KIEU_KHOP[t['kieu']],
                'Độ đặc trưng (IDF)': round(dac_trung.get(t['tu_khoa'], 0), 2)} for t in kq['tu_khoa']]),
                hide_index=True, use_container_width=True)
        else:
            st.write('Không có từ khóa nào, chuyển sang so chữ trùng với từng Khoản.')

        buoc('Lan truyền sang từ khóa liên quan')
        lq = [t for t, (m, tu) in kq['kich_hoat'].items() if tu]
        if lq:
            st.write(f'Lan 1 bước sang **{len(lq)}** từ khóa liên quan, mỗi từ chỉ nhận mức kích hoạt {he_so:g}: '
                     + ', '.join(lq[:8]) + (', …' if len(lq) > 8 else ''))
        else:
            st.write('Không có từ khóa liên quan.')

        buoc('Nhận diện khung câu hỏi')
        if kq.get('khung'):
            for k in kq['khung']:
                st.write(f'**{k["ten"]}** → ưu tiên Điều {", ".join(map(str, k["dieu"]))}')
        else:
            st.write('Câu không thuộc khung nào.')

        buoc('Chấm điểm và xếp hạng các Khoản')
        diem = kq.get('tat_ca_diem', {})
        if diem:
            st.dataframe(pd.DataFrame([{'Hạng': i + 1, 'Khoản': ten_khoan(ma), 'Tên Điều': kho.van_ban[ma]['ten_dieu'],
                                        'Điểm': round(diem[ma], 2)} for i, ma in enumerate(kq.get('xep_hang', [])[:5])]),
                         hide_index=True, use_container_width=True)
        if kq['kich_hoat']:
            st.graphviz_chart(ve(kq, kho, mang, buoc=5), use_container_width=True)
            st.caption('Cam: từ khóa trong câu · Vàng: từ khóa liên quan · Xanh đậm: Khoản được chọn. '
                       'Số trên mũi tên là điểm cộng.')

    chuoi = sd['chuoi'] if sd else []
    if chuoi or muc_tieu:
        buoc('Suy diễn bằng luật NẾU–THÌ')
        if chuoi:
            st.write('Từ thông tin trong câu, áp dụng luật:')
            giai_thich_luat(chuoi, sd['su_kien'])
        if muc_tieu:
            kq_lui = suy_dien_lui(muc_tieu, {**biet, **st.session_state.tl.get(cau, {})}, kho)
            da_co = {l['ma'] for l in chuoi}
            them = [l for l in kq_lui['chuoi'] if l['ma'] not in da_co]
            st.write(f'Để tính **{_nho(MUC_TIEU[muc_tieu])}**' + (':' if them else ' cần thêm thông tin.'))
            giai_thich_luat(them, kq_lui['biet'])
            if kq_lui['trang_thai'] == 'can_hoi':
                st.write(f'Còn thiếu: **{_nho(ten_de_doc(kq_lui["hoi"]))}** → hỏi lại người dùng (tab Câu trả lời).')

    buoc('So sánh với tìm kiếm Ctrl+F')
    hien_so_sanh(ss, tu_choi='Không tìm thấy quy định phù hợp' if not ss['nhom'] else '')


# ---------------- Bảng hiệu + điểm đánh giá ----------------
def bang_hieu(tieu_de: str, mo_ta: str):
    st.markdown(f'<div class="bang-hieu"><h1>⚖️ {tieu_de}</h1><p>{mo_ta}</p></div>', unsafe_allow_html=True)
    def tat_ca(bo):
        df = TONG_DG.get(bo)
        t = df[df.iloc[:, 0] == 'TẤT CẢ'] if df is not None else []
        return t.iloc[0] if len(t) else None
    dev, test = tat_ca('dev'), tat_ca('test')
    if dev is None:
        return
    so_cau = lambda r: f'{int(r.iloc[1]):,}'.replace(',', '.') + ' câu'
    a, b, c, d = st.columns(4)
    a.metric('📝 Tập dev – đúng top 3', f'{dev.iloc[3]:.1f}%', f'+{dev.iloc[3] - dev.iloc[5]:.1f} so với Ctrl+F')
    b.metric('📝 Tập dev – đúng ngay câu 1', f'{dev.iloc[2]:.1f}%', so_cau(dev) + ' · dùng để chỉnh', delta_color='off')
    if test is not None:
        c.metric('🧪 Tập test – đúng top 3', f'{test.iloc[3]:.1f}%', f'+{test.iloc[3] - test.iloc[5]:.1f} so với Ctrl+F')
        d.metric('🧪 Tập test – đúng ngay câu 1', f'{test.iloc[2]:.1f}%', so_cau(test) + ' · câu mới, chạy 1 lần',
                 delta_color='off')


# ---------------- Thanh bên ----------------
with st.sidebar:
    st.header('⚖️ Tra cứu Luật BHYT')
    che_do = st.radio('Chọn chức năng', ['💬 Hỏi đáp', '🧩 Tư vấn quyền lợi', '📖 Tra theo Điều / từ khóa',
                                         '📊 Kết quả đánh giá'])
    st.divider()
    O_DEMO = st.empty()             # bảng điểm buổi demo: vẽ SAU CÙNG để đếm cả câu vừa hỏi
    st.subheader('Cơ sở tri thức')
    c_nam_o, c_lq = mang.so_cung()
    st.write(f'- {len({k["dieu"] for k in kho.van_ban.values()})} Điều, {len(kho.van_ban)} Khoản\n'
             f'- {len(kho.tu_khoa)} từ khóa\n- {c_nam_o + c_lq} cung trong mạng ngữ nghĩa\n'
             f'- {len(kho.luat)} luật NẾU–THÌ\n- {len(kho.cau_hoi)} câu hỏi mẫu')
    with st.expander('Tùy chỉnh thuật giải'):
        he_so = st.slider('Mức kích hoạt của từ khóa liên quan', 0.0, 0.5, HE_SO_LAN, 0.01)
        so_kq = st.slider('Số Điều/Khoản trả về', 1, 5, 3)
    st.caption('Văn bản: Luật Bảo hiểm y tế, văn bản hợp nhất số 40/VBHN-VPQH ngày 16/3/2026.')


def xoa_lich_su():
    st.session_state.lich_su, st.session_state.tl, st.session_state.chon = [], {}, {}


def bang_diem_demo():
    ls = st.session_state.lich_su
    if not ls:
        return
    with O_DEMO.container():
        st.subheader('📈 Buổi demo này')
        cham_duoc = [x for x in ls if x['co_dap_an']]
        st.write(f'- Đã hỏi **{len(ls)}** câu')
        if cham_duoc:
            st.write(f'- Câu có đáp án mẫu: **{len(cham_duoc)}**\n'
                     f'- 🧠 Hệ thống đúng: **{sum(1 for x in cham_duoc if x["nhom"])}**\n'
                     f'- 🔎 Ctrl+F đúng: **{sum(1 for x in cham_duoc if x["thuong"])}**')
        with st.expander('Lịch sử câu hỏi'):
            for x in reversed(ls[-10:]):
                st.caption('• ' + x['cau'])
        st.button('🧹 Xóa lịch sử và ngữ cảnh', use_container_width=True, on_click=xoa_lich_su)
        st.divider()


# ================= 💬 Hỏi đáp =================
# ==== Major overhaul by Phúc 'Marshal' Đường:
# Các đoạn code bên dưới hoàn toàn được xử lý bằng con người, NÓI KHÔNG với code gen tùm lum
# từ AI (as usual :D). Ý tưởng thuật toán và phương án triển khai có tham khảo và phản biện từ
# Gemini :D
# - ý tưởng: viết lại hàm tra_loi_cau này, tận dụng các hàm đã viết một cách tối đa và ưu tiên
#   chặn các câu hỏi không hợp lệ từ offline (không lạm dụng sử dụng API)
# - triển khai: sẽ có 2 hàm chính
#    * phân loại câu hỏi (question_check): mục đích là tận dụng 2 hàm doc_duoc và tra_cuu. Sẽ
#      trả về 3 trường hợp: GO_BUA - user viết linh tinh (tận dụng doc_duoc), HOP_LE - câu hỏi
#      có vẻ ổn (tận dụng tra_cuu), và NGOAI_LINH_VUC - hỏi ko đúng domain
#      Để đảm bảo không bị đánh lừa bởi các từ đồng nghĩa hay câu hỏi kỳ cục mà pass, sau khi
#      pass 2 hàm trên sẽ đẩy về LLM check 1 lần cuối cùng, khi đó mới trả về tính hợp lệ của
#      câu hỏi
#    * trả lời câu hỏi (tra_loi_cau): sau khi pass được bước phân loại, bắn câu hỏi và context
#      lên cho LLM trả lời
# - tại sao phải làm như vầy?
#    + tận dụng lại các hàm đã viết, tránh viết lại toàn bộ và khó kiểm soát (hay nói đúng hơn
#      là vì giờ mà tháo hết ra sửa thì ko biết tới mùa quýt nào mới xong :D)
#    + thử khắc phục điểm yếu hiện tại là câu trả lời thiếu tự nhiên, nhưng không được quá lạm
#      dụng LLM kiểu câu nào cũng đẩy hết cho nó xử lý
#    + các câu hỏi về pháp lý phải có dẫn chứng và quy định cụ thể cũng như văn phong rõ ràng
#    => kiến trúc hybrid (xử lý sơ bộ bằng các hàm và phương pháp xử lý văn bản, và câu trả lời
#       sử dụng LLM có tham chiếu knowledge base) là phương án tối ưu nhất
def question_check(cau, kho, mang):
    if not doc_duoc(cau, kho.tu_vung) and not tim_so_dieu(cau):
        return 'GO_BUA'
    kq = tra_cuu(cau, kho, mang, trong_linh_vuc=True)
    if ((kq['ngoai_linh_vuc']) | (loai_bao_hiem_khac(cau) is not None)):
        return 'NGOAI_LINH_VUC'
    prompt = f"""
        Phân loại câu hỏi sau vào một trong 3 nhóm:
        1. 'HOP_LE': Câu hỏi liên quan đến bảo hiểm y tế, sức khỏe, bệnh viện, thủ tục hành chính công.
        2. 'NGOAI_LINH_VUC': Câu hỏi về thời tiết, bóng đá, nấu ăn, bảo hiểm xe máy...
        3. 'GO_BUA': Ký tự vô nghĩa, nhảm nhí.

        Câu hỏi: "{cau}"
        Chỉ trả về 1 từ duy nhất là tên nhóm.
        """
    try:
        response = llm.generate_content(prompt)
        res_text = response.text.strip().upper()
        if 'HOP_LE' in res_text: return 'HOP_LE'
        if 'GO_BUA' in res_text: return 'GO_BUA'
        return 'NGOAI_LINH_VUC'
    except:
        return 'HOP_LE' # ko bắn API được hoặc lỗi thì cho đi tiếp luôn


def tra_loi_cau(cau: str, so: int, nc: dict) -> dict:
    # check valid câu hỏi
    _check = question_check(cau, kho, mang)
    if (_check == 'GO_BUA'):
        tu_choi_lich_su('khong_doc_duoc', cau, so=so)
        return {}
    elif (_check == 'NGOAI_LINH_VUC'):
        tu_choi_lich_su('ngoai_linh_vuc', cau, loai_bao_hiem_khac(cau), so=so)
        return{}

    # 1) Ngữ cảnh: câu hỏi tiếp theo mượn đối tượng của câu trước
    sk_cau = rut_su_kien(cau, kho)
    cau_tra, muon = cau, None
    if cau not in st.session_state.bo_nc:
        cau_tra, muon = them_ngu_canh(cau, {a: v[0] for a, v in sk_cau.items()}, nc)
    # chỉ mượn ngữ cảnh khi chính câu này có từ khóa BHYT ("Thế đóng bao nhiêu?" có "đóng";
    # "Thời tiết hôm nay thế nào" thì không) – tránh biến câu ngoài lĩnh vực thành câu về BHYT
    if muon and not tra_cuu(cau, kho, mang, trong_linh_vuc=True)['tu_khoa']:
        cau_tra, muon = cau, None
    if muon:
        a, b = st.columns([4, 1])
        a.info(f'🔁 Hiểu theo câu trước: đang hỏi về **{muon}**')
        if b.button('Không, đây là câu mới', key=f'nc{so}', use_container_width=True):
            st.session_state.bo_nc.add(cau)
            st.rerun()

    # câu hỏi tiếp theo (đã mượn ngữ cảnh) thừa hưởng lĩnh vực BHYT của câu trước, trừ khi hỏi bảo hiểm khác
    kq = tra_cuu(cau_tra, kho, mang, he_so_lan=he_so, so_ket_qua=so_kq,
                 trong_linh_vuc=bool(muon) and not loai_bao_hiem_khac(cau))

    # 3) Câu mơ hồ -> hỏi lại
    hai = mo_ho(kq, kho)
    chon = st.session_state.chon.get(cau)
    if hai and not chon:
        st.markdown('<div class="the the-do">🤔 <b>Câu hỏi hơi chung chung.</b> Bạn muốn hỏi về:</div>',
                    unsafe_allow_html=True)
        cot = st.columns(2)
        for i, ma in enumerate(hai):
            if cot[i].button(f'{ten_khoan(ma)} – {kho.van_ban[ma]["ten_dieu"]}', key=f'mh{so}_{i}',
                             use_container_width=True):
                st.session_state.chon[cau] = ma
                st.rerun()
    if chon:
        kq['ket_qua'].sort(key=lambda r: r['ma'] != chon)

    nhom = [r['ma'] for r in kq['ket_qua']]
    ss = cham(cau, nhom)
    sk = rut_su_kien(cau_tra, kho)
    biet = {a: v[0] for a, v in sk.items()}
    ghi_lich_su(cau, biet, ket_qua_lich_su(ss))
    so_tien = doc_so_tien(cau)
    muc_tieu = chon_muc_tieu(kq.get('cau_chuan_hoa', cau_tra), {t['tu_khoa'] for t in kq['tu_khoa']},
                             so_tien is not None)
    # "lương tôi 8 triệu ... đóng bao nhiêu": có tiền lương tháng -> người đi làm hưởng lương (Điều 12.1),
    # người lao động và cán bộ, công chức cùng một mức đóng (Điều 13.1) nên không cần hỏi lại đối tượng
    if (muc_tieu == 'muc_dong' and so_tien and 'doi_tuong' not in biet
            and 'lương' in cau.lower() and 'lương hưu' not in cau.lower()):
        biet['doi_tuong'] = 'người lao động'
    sd = suy_dien(sk, kho) if sk else None

    tab_tl, tab_qt = st.tabs(['💬 Câu trả lời', '🔍 Quy trình xử lý'])
    with tab_tl:
        if not kq['ket_qua']:
            st.warning('Xin lỗi, mình chưa tìm thấy quy định phù hợp 🙏. Bạn thử diễn đạt khác nhé.')
        else:
            suy = None
            if muc_tieu:
                with st.container(border=True):
                    kq_lui = phong_van(cau, muc_tieu, biet, so_tien, gon=True)
                if kq_lui['trang_thai'] != 'khong_ket_luan':
                    suy = (MUC_TIEU[muc_tieu], kq_lui['biet'].get(muc_tieu) if kq_lui['trang_thai'] == 'xong' else None)

            with st.chat_message("assistant", avatar="🤖"):
                with st.spinner("AI đang phân tích luật..."):
                    res = generate_answer(cau, model, knowledge_base, llm)
                    st.markdown(f"**Kết luận từ AI:**\n\n{res}")

            st.divider()

            expander = st.expander("Xem các điều khoản căn cứ", expanded=False)
            with expander:
                st.markdown('#### 📜 3 quy định liên quan nhất')
                st.markdown('**📖 Trích nguyên văn Luật:**')
                lst_luat = search_kb(cau, model, knowledge_base)
                for _i in lst_luat:
                    # Lấy chunk info từ vector search
                    chunk_info = knowledge_base['chunks'][_i]
                    article_id = chunk_info['article_id']

                    # Lấy thông tin Điều từ knowledge_base['articles']
                    art_info = knowledge_base['articles'].get(article_id, {})
                    art_title = art_info.get('title', f'Điều {article_id}')
                    art_content = art_info.get('content', '')

                    # Hiển thị đẹp mắt trên Streamlit
                    st.markdown(f"**📌 {art_title}**")
                    st.caption(f"Khoản khớp: {chunk_info['content']}")
                    with st.container(border=True):
                        st.text(art_content)
    with tab_qt:
        quy_trinh(kq, cau, cau_tra, muon, sd, muc_tieu, biet, ss)
    return biet


if che_do == '💬 Hỏi đáp':
    bang_hieu('Hỏi đáp Luật Bảo hiểm y tế',
              'Hệ cơ sở tri thức: mạng ngữ nghĩa + luật NẾU–THÌ. Gõ câu hỏi bình thường, không dấu hay sai chính tả đều được.')
    with st.expander('🎬 Kịch bản demo: bấm để hỏi', expanded=not st.session_state.cau):
        cot = st.columns(4)
        for i, (nhan, c, y) in enumerate(KICH_BAN):
            cot[i % 4].button(nhan, key=f'kb{i}', help=f'{c}\n\n→ {y}', on_click=dat_cau, args=(c,),
                              use_container_width=True)
    cau = st.text_input('Câu hỏi của bạn', key='cau', placeholder='Ví dụ: Sinh viên có phải mua bảo hiểm y tế không?')

    st.caption('Hỏi nhiều câu một lúc: ngăn các câu bằng dấu "?" hoặc dấu ";".')

    if cau.strip():
        cac_cau = tach_cau_hoi(cau)
        # ngữ cảnh của câu đầu: câu hỏi gần nhất KHÔNG thuộc lượt hỏi này
        truoc = [x for x in st.session_state.lich_su if x['cau'] not in cac_cau]
        nc = truoc[-1]['su_kien'] if truoc else {}
        if len(cac_cau) > 1:
            st.info(f'Bạn hỏi **{len(cac_cau)}** câu. Hệ thống trả lời lần lượt từng câu.')
        for so, c in enumerate(cac_cau):
            if len(cac_cau) > 1:
                st.markdown(f'### ❓ Câu {so + 1}: {c}')
            nc = tra_loi_cau(c, so, nc) or nc
            if len(cac_cau) > 1 and so < len(cac_cau) - 1:
                st.divider()

# ================= 🧩 Tư vấn quyền lợi =================
elif che_do == '🧩 Tư vấn quyền lợi':
    bang_hieu('Tư vấn quyền lợi BHYT',
              'Suy diễn lùi: hệ thống bắt đầu từ điều bạn muốn biết, rồi hỏi đúng những thông tin còn thiếu.')
    muc_tieu = st.radio('Bạn muốn biết điều gì?', list(MUC_TIEU)[:3], format_func=MUC_TIEU.get, horizontal=True)
    with st.container(border=True):
        phong_van(f'tu_van|{muc_tieu}', muc_tieu, {}, gon=True)

# ================= 📖 Tra theo Điều / từ khóa =================
elif che_do == '📖 Tra theo Điều / từ khóa':
    bang_hieu('Tra cứu theo Điều hoặc từ khóa', 'Gõ số Điều (ví dụ Điều 22, Khoản 4 Điều 12) hoặc một từ khóa (ví dụ mức hưởng).')
    tu = st.text_input('Số Điều hoặc từ khóa')
    if tu.strip():
        if tim_so_dieu(tu):
            ds = tra_theo_dieu(tu, kho)
            if not ds:
                st.warning('Không có Điều/Khoản này trong Luật.')
            else:
                k = kho.van_ban[ds[0]]
                st.subheader(f'Điều {k["dieu"]}. {k["ten_dieu"]}')
                for ma in ds:
                    hien_khoan(ma, [], mo=True)
        else:
            ds = tra_theo_tu_khoa(tu, kho)
            st.write(f'Tìm thấy **{len(ds)}** Khoản chứa "{tu}".')
            for i, ma in enumerate(ds[:30]):
                hien_khoan(ma, [tu], mo=(i < 3))
            if len(ds) > 30:
                st.caption('Chỉ hiện 30 Khoản đầu tiên. Hãy dùng từ khóa cụ thể hơn.')

# ================= 📊 Kết quả đánh giá =================
else:
    bang_hieu('Kết quả đánh giá', 'Chia 70% dev (dùng để chỉnh từ khóa, hệ số) – 30% test (câu mới, chỉ chạy 1 lần '
              'sau khi đã chốt hệ thống). Chạy: python cong_cu/cham_diem.py [test]')
    if not TONG_DG:
        st.warning('Chưa có file du_lieu/ket_qua_danh_gia.xlsx. Hãy chạy: python cong_cu/cham_diem.py')
    if 'dev' in TONG_DG and 'test' in TONG_DG:
        st.subheader('So sánh dev và test (đúng trong top 3, %)')
        dv, ts = TONG_DG['dev'], TONG_DG['test']
        ss = pd.DataFrame({'Loại câu hỏi': dv.iloc[:, 0], 'Dev – hệ thống': dv.iloc[:, 3],
                           'Test – hệ thống': ts.set_index(ts.columns[0]).reindex(dv.iloc[:, 0]).iloc[:, 2].values,
                           'Test – Ctrl+F': ts.set_index(ts.columns[0]).reindex(dv.iloc[:, 0]).iloc[:, 4].values})
        st.bar_chart(ss.set_index('Loại câu hỏi'), stack=False, color=['#2A9D8F', '#E76F51', '#ADB5BD'], height=380)
        st.info('Test thấp hơn dev là vì từ điển từ khóa và các hệ số được chỉnh theo câu dev; với câu hỏi mới, '
                'nhiều cách nói chưa có trong từ điển. Đây là con số trung thực về khả năng với câu hỏi chưa gặp.')
    for bo, ten in (('dev', '📝 Tập dev'), ('test', '🧪 Tập test')):
        if bo in TONG_DG:
            bang = TONG_DG[bo].rename(columns={TONG_DG[bo].columns[0]: 'Loại câu hỏi'})
            st.subheader(ten)
            st.dataframe(bang, hide_index=True, use_container_width=True)
    nk = GOC / 'NHAT_KY_CAI_TIEN.md'
    if nk.exists():
        vong = []
        for dong in nk.read_text(encoding='utf-8').splitlines():
            o = [x.strip() for x in dong.strip().strip('|').split('|')]
            if len(o) == 6 and o[0].isdigit():
                so = [float(re.sub(r'[^\d,]', '', x).replace(',', '.') or 0) for x in o[3:6]]
                vong.append({'Vòng': int(o[0]), 'Bộ câu': o[1], 'Thay đổi': re.sub(r'\*', '', o[2]),
                             'Hệ thống top 1': so[0], 'Hệ thống top 3': so[1], 'Ctrl+F top 3': so[2]})
        if vong:
            st.subheader('📈 Quá trình cải tiến qua từng vòng (đánh giá → ghi vấn đề → sửa → đánh giá lại)')
            df = pd.DataFrame(vong)
            st.line_chart(df.set_index('Vòng')[['Hệ thống top 1', 'Hệ thống top 3', 'Ctrl+F top 3']],
                          color=['#E9C46A', '#2A9D8F', '#ADB5BD'], height=320)
            st.dataframe(df, hide_index=True, use_container_width=True)

bang_diem_demo()

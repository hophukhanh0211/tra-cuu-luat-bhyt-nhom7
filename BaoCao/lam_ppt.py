"""Dựng PPT thuyết trình đồ án BHYT (python-pptx). Số liệu cuối đọc từ du_lieu/*.xlsx."""
import sys
from pathlib import Path
from openpyxl import load_workbook
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION

GOC = Path(r'c:/Users/Asus/OneDrive/Desktop/AI_ĐH CNTT/Học kì 3/Tri_tue_nhan_tao/DoAn_CK/ChuongTrinh')
NHAP = Path(r'C:/Users/Asus/AppData/Local/Temp/claude/806ab3a460d3ae25/7a010e17-af8c-4360-a4a3-e663227055e7/scratchpad')
RA = Path(sys.argv[1]) if len(sys.argv) > 1 else NHAP / 'BaoCao_Nhom7.pptx'

DARK, TEAL, LIGHT, ACCENT = '0B3C49', '137C7A', 'E3F1EF', 'D9622B'
TEXT, MUTED, WHITE, GRAYBG = '1F2A30', '5B6B70', 'FFFFFF', 'F3F6F6'
FH, FB = 'Cambria', 'Calibri'


def rgb(h):
    return RGBColor.from_string(h)


def doc_tong(ten):
    ws = load_workbook(GOC / 'du_lieu' / ten, read_only=True)['tong_hop']
    hang = list(ws.iter_rows(values_only=True))
    return {r[0]: dict(zip(hang[0], r)) for r in hang[1:]}


DEV, TEST = doc_tong('ket_qua_danh_gia.xlsx'), doc_tong('ket_qua_test.xlsx')
K1, K3, C1, C3 = ('Nhóm – đúng top-1 (%)', 'Nhóm – đúng top-3 (%)', 'Ctrl+F – đúng top-1 (%)',
                  'Ctrl+F – đúng top-3 (%)')
S = lambda x: f'{x:.1f}'.replace('.', ',')
T, D = TEST['TẤT CẢ'], DEV['TẤT CẢ']
THAT = TEST.get('Câu hỏi thật của người dân')
SO_TEST = T['Số câu']

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def nen(slide, mau):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(mau)


def chu(slide, x, y, w, h, noi_dung, size=16, mau=TEXT, dam=False, font=FB, can=PP_ALIGN.LEFT,
        giua=False, nghieng=False, cach=4):
    """noi_dung: chuỗi hoặc danh sách đoạn; mỗi đoạn là chuỗi hoặc list các (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if giua:
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    doan = noi_dung if isinstance(noi_dung, list) else [noi_dung]
    for i, d in enumerate(doan):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = can
        p.space_after = Pt(cach)
        runs = d if isinstance(d, list) else [(d, {})]
        for t, o in runs:
            r = p.add_run()
            r.text = t
            f = r.font
            f.size = Pt(o.get('size', size))
            f.bold = o.get('dam', dam)
            f.italic = o.get('nghieng', nghieng)
            f.name = o.get('font', font)
            f.color.rgb = rgb(o.get('mau', mau))
    return tb


def hop(slide, x, y, w, h, mau=LIGHT, vien=None, bo=True):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if bo else MSO_SHAPE.RECTANGLE,
                               Inches(x), Inches(y), Inches(w), Inches(h))
    if bo:
        s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(mau)
    if vien:
        s.line.color.rgb = rgb(vien)
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def tron(slide, x, y, d, so, mau=TEAL, size=18):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(mau)
    s.line.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = p.add_run()
    r.text = str(so)
    r.font.size, r.font.bold, r.font.name = Pt(size), True, FH
    r.font.color.rgb = rgb(WHITE)
    return s


def tieu_de(slide, text, buoc=None):
    x = 0.6
    if buoc is not None:
        tron(slide, 0.6, 0.42, 0.62, buoc)
        x = 1.38
    chu(slide, x, 0.35, 11.5, 0.8, text, size=30, mau=DARK, dam=True, font=FH, giua=True)


def bang(slide, x, y, w, cot_w, hang, size=13, dau=TEAL, cao=0.42):
    rows, cols = len(hang), len(hang[0])
    shp = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(cao * rows))
    tb = shp.table
    for j, cw in enumerate(cot_w):
        tb.columns[j].width = Inches(cw)
    for i, r in enumerate(hang):
        for j, v in enumerate(r):
            c = tb.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            runs = v if isinstance(v, list) else [(str(v), {})]
            p = tf.paragraphs[0]
            for t, o in runs:
                rr = p.add_run()
                rr.text = t
                rr.font.size = Pt(o.get('size', size))
                rr.font.name = FB
                rr.font.bold = o.get('dam', i == 0)
                rr.font.color.rgb = rgb(WHITE if i == 0 else o.get('mau', TEXT))
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(dau if i == 0 else (WHITE if i % 2 else GRAYBG))
    return tb


def ghi_chu(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def anh(slide, ten, x, y, w=None, h=None):
    p = NHAP / ten
    return slide.shapes.add_picture(str(p), Inches(x), Inches(y),
                                    Inches(w) if w else None, Inches(h) if h else None)


def nguon(slide, text):
    chu(slide, 0.6, 6.95, 12.1, 0.35, text, size=11, mau=MUTED, nghieng=True)


def vet(slide, x, y, w, h, dong, tieu=None, size=12.5):
    """Khung 'vết chạy thật': nền xám, chữ Consolas. dong: list chuỗi hoặc list (text, {opts})."""
    hop(slide, x, y, w, h, GRAYBG)
    y0 = y + 0.12
    if tieu:
        chu(slide, x + 0.2, y0, w - 0.4, 0.4, tieu, size=14, mau=TEAL, dam=True)
        y0 += 0.42
    chu(slide, x + 0.2, y0, w - 0.4, h - (y0 - y) - 0.1, dong, size=size, font='Consolas', cach=3)


def cau_hoi(slide, y, text, nhan='Câu hỏi chạy thử: '):
    hop(slide, 0.6, y, 12.1, 0.62, DARK)
    chu(slide, 0.85, y + 0.02, 11.6, 0.58, [[(nhan, {'dam': True, 'mau': '8FD3C9'}), (text, {})]],
        size=16, mau=WHITE, giua=True)


# ---------------------------------------------------------------- 1. Trang bìa
s = prs.slides.add_slide(BLANK)
nen(s, DARK)
chu(s, 0.8, 1.6, 11.5, 0.5, 'ĐỒ ÁN CUỐI KỲ · MÔN TRÍ TUỆ NHÂN TẠO', size=16, mau='8FD3C9', dam=True)
chu(s, 0.8, 2.15, 11.5, 1.6, 'Hệ thống tra cứu Luật Bảo hiểm y tế', size=48, mau=WHITE, dam=True, font=FH)
chu(s, 0.8, 3.55, 11.5, 0.6, 'Hệ cơ sở tri thức: mạng ngữ nghĩa, lan truyền kích hoạt và luật NẾU–THÌ',
    size=22, mau='CFE8E4')
chu(s, 0.8, 5.2, 11.5, 1.2, ['Nhóm 7 · Lớp CS106.G11.CN2.TTNT',
                            'Giảng viên hướng dẫn: PGS.TS. Nguyễn Đình Hiển'], size=18, mau=WHITE)
ghi_chu(s, 'Chào thầy và các bạn. Nhóm 7 trình bày đồ án: Hệ thống tra cứu Luật Bảo hiểm y tế, '
           'xây dựng theo hướng hệ cơ sở tri thức.')

# ---------------------------------------------------------------- 2. Bài toán
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bài toán: hỏi bằng lời thường, trả về đúng Khoản luật')
the = [
    ('Kiểu 1 · Tra cứu quy định', ['Gõ "Điều 22", "Khoản 4 Điều 12"', 'hoặc một từ khóa: "thẻ bảo hiểm y tế"',
                                   '→ hiện nguyên văn Điều, Khoản']),
    ('Kiểu 2 · Tra cứu theo ngữ nghĩa', ['Gõ câu hỏi như người dân hỏi:', '"sv kham trai tuyen o benh vien tinh dc tra bao nhieu"',
                                        '→ Điều 22 Khoản 4, quỹ trả 32%']),
    ('Cái khó', ['Gõ không dấu, viết tắt, sai chính tả', 'Lời thường khác chữ trong luật ("công ty" ≠ "người sử dụng lao động")',
                 'Câu dài, nhiều thông tin thừa']),
]
for i, (td, nd) in enumerate(the):
    x = 0.6 + i * 4.1
    hop(s, x, 1.55, 3.85, 3.9, LIGHT if i < 2 else 'FBEDE4')
    chu(s, x + 0.25, 1.75, 3.4, 0.5, td, size=20, mau=DARK if i < 2 else ACCENT, dam=True, font=FH)
    chu(s, x + 0.25, 2.4, 3.4, 2.9, nd, size=16, cach=10)
chu(s, 0.6, 5.75, 12.1, 0.9, [[('Văn bản: ', {'dam': True}),
                              ('Luật Bảo hiểm y tế, văn bản hợp nhất 40/VBHN-VPQH ngày 16/3/2026 · 57 Điều · 245 Khoản. ', {}),
                              ('Yêu cầu của thầy: ', {'dam': True}),
                              ('xây dựng keyphrase, đặc tả khái niệm và dạng luật, thu thập câu hỏi, thiết kế giải pháp trả lời.', {})]],
    size=15, mau=MUTED)
ghi_chu(s, 'Thầy yêu cầu 2 bài toán: tra cứu quy định và tra cứu theo ngữ nghĩa đơn giản của câu hỏi. '
           'Cái khó là người dân gõ không dấu, viết tắt, và dùng lời thường khác hẳn chữ trong luật.')

# ---------------------------------------------------------------- 3. Quy trình
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Quy trình làm: 8 bước')
buoc = [('Thu thập văn bản', 'Luật BHYT còn hiệu lực'), ('Cắt Điều, Khoản', '245 Khoản = đơn vị trả lời'),
        ('Cơ sở tri thức', 'Từ khóa, mạng ngữ nghĩa, NẾU–THÌ'), ('Chuẩn hóa câu hỏi', 'Không dấu, viết tắt, Telex'),
        ('Lan truyền kích hoạt', 'Tìm Khoản phù hợp nhất'), ('Chấm điểm bổ trợ', 'BM25, loại câu hỏi, khung'),
        ('Suy diễn', 'Tiến và lùi trên NẾU–THÌ'), ('Web và đánh giá', 'Demo, dev, 5-fold, test')]
for i, (a, b) in enumerate(buoc):
    hang_, cot = divmod(i, 4)
    x, y = 0.6 + cot * 3.15, 1.7 + hang_ * 2.55
    hop(s, x, y, 2.9, 2.1, LIGHT)
    tron(s, x + 0.2, y + 0.2, 0.62, i + 1, TEAL if i < 7 else ACCENT)
    chu(s, x + 0.2, y + 0.95, 2.6, 0.5, a, size=18, mau=DARK, dam=True, font=FH)
    chu(s, x + 0.2, y + 1.45, 2.6, 0.6, b, size=14, mau=MUTED)
ghi_chu(s, 'Nhóm làm theo 8 bước. Các slide sau đi lần lượt từng bước: kỹ thuật gì, vì sao dùng, và một ví dụ.')

# ---------------------------------------------------------------- 4. Bước 1–3
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bước 1–3: từ văn bản luật thành cơ sở tri thức', 3)
so = [('245', 'Khoản', '57 Điều; mỗi Khoản là một\nđơn vị câu trả lời'),
      ('154', 'từ khóa (keyphrase)', '1.498 cách viết khác nhau\n(thẻ bhyt, thẻ bảo hiểm…)'),
      ('1.180', 'cung mạng ngữ nghĩa', 'từ khóa → Khoản\ntừ khóa → từ khóa liên quan'),
      ('41', 'luật NẾU–THÌ', 'đặc tả dạng luật\ntính mức hưởng')]
for i, (a, b, c) in enumerate(so):
    x = 0.6 + i * 3.15
    chu(s, x, 1.45, 2.9, 0.9, a, size=44, mau=TEAL, dam=True, font=FH)
    chu(s, x, 2.3, 2.9, 0.4, b, size=16, mau=DARK, dam=True)
    chu(s, x, 2.7, 2.9, 0.8, c, size=13, mau=MUTED)
bang(s, 0.6, 3.85, 12.1, [2.4, 3.0, 1.6, 5.1], [
    ['Từ khóa', 'Cách nói khác', 'Nằm ở', 'Liên quan tới'],
    ['thẻ bảo hiểm y tế', 'thẻ bhyt; thẻ bảo hiểm', 'Điều 16; 17', 'mức hưởng; khám chữa bệnh'],
    ['học sinh, sinh viên', 'sinh viên; hssv', 'Điều 12', 'đối tượng tham gia'],
], size=14)
hop(s, 0.6, 5.4, 12.1, 1.05, 'FBEDE4')
chu(s, 0.85, 5.5, 11.7, 0.9, [[('Luật NẾU–THÌ (R29): ', {'dam': True, 'mau': ACCENT}),
                              ('NẾU đối tượng = học sinh, sinh viên THÌ mức hưởng = 80%  ', {}),
                              ('(Điều 22 Khoản 1 điểm e)', {'mau': MUTED})],
                             [('Vì sao: ', {'dam': True}),
                              ('máy không hiểu văn bản thô; phải biểu diễn tri thức thành khái niệm, quan hệ và luật thì mới suy luận được.', {})]],
    size=15)
ghi_chu(s, 'Bước 1–3: tải luật, cắt thành 245 Khoản, rồi xây cơ sở tri thức gồm 154 từ khóa với gần 1.500 cách viết, '
           'mạng ngữ nghĩa 1.180 cung và 41 luật NẾU–THÌ.')

# ---------------------------------------------------------------- 4a. Cơ sở tri thức chi tiết
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Cơ sở tri thức: 5 file Excel, mỗi file một loại tri thức', 3)
bang(s, 0.6, 1.4, 12.1, [2.3, 1.2, 3.6, 5.0], [
    ['File (du_lieu/)', 'Số dòng', 'Vai trò trong hệ tri thức', 'Một dòng thật trong file'],
    ['van_ban.xlsx', '245', 'Tập tài liệu (Doc): mỗi Khoản là một đơn vị trả lời',
     'Chương I · Điều 1 · Khoản 1: "Luật này quy định về chế độ, chính sách bảo hiểm y tế…"'],
    ['tu_khoa.xlsx', '154', 'Khái niệm (Key) = đỉnh mạng; cung tới Khoản và tới khái niệm liên quan',
     'đối tượng tham gia | cách nói: ai phải tham gia; ai phải mua… | liên quan: mức đóng; thẻ BHYT | Khoản chính: 12.1–12.5'],
    ['neu_thi.xlsx – luat', '41', 'Luật NẾU–THÌ (quan hệ giữa thuộc tính)',
     'R01: NẾU doi_tuong = trẻ em dưới 6 tuổi THÌ nhom_tham_gia = nhóm do ngân sách nhà nước đóng (12.3)'],
    ['neu_thi.xlsx – su_kien', '21', 'Cách rút sự kiện từ câu hỏi', '"trẻ em dưới 6 tuổi", "3 tuổi"… → doi_tuong = trẻ em dưới 6 tuổi'],
    ['cau_hoi.xlsx', '265', 'Câu hỏi mẫu có đáp án và căn cứ', '"Sinh viên có bắt buộc tham gia BHYT không?" → Có… (12.4)'],
    ['tra_loi_khoan.xlsx', '245', 'Câu trả lời lời thường cho từng Khoản', '1.1: "Luật BHYT quy định về đối tượng tham gia, mức đóng, cách đóng…"'],
], size=12, cao=0.66)
hop(s, 0.6, 6.15, 12.1, 0.7, LIGHT)
chu(s, 0.85, 6.18, 11.6, 0.64, [[('Mạng ngữ nghĩa có 3 loại đỉnh: ', {'dam': True}),
    ('từ khóa trong câu → từ khóa liên quan → Khoản luật; khoảng 1.180 cung. ', {}),
    ('Sửa tri thức chỉ cần sửa Excel, không sửa code.', {'dam': True, 'mau': TEAL})]], size=14, giua=True)
ghi_chu(s, 'Toàn bộ tri thức nằm trong 5 file Excel. Bảng này cho thấy một dòng thật của từng file để thấy tri thức được biểu diễn ra sao.')

# ---------------------------------------------------------------- 5. Bước 4 chuẩn hóa
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bước 4: chuẩn hóa câu hỏi để chịu được cách gõ thật', 4)
bang(s, 0.6, 1.5, 12.1, [3.4, 4.3, 4.4], [
    ['Người dùng gõ', 'Hệ thống hiểu là', 'Kỹ thuật'],
    ['sv co dc bhyt ko', 'sinh viên có được bảo hiểm y tế không', 'Bung chữ viết tắt'],
    ['baor hieemr', 'bảo hiểm', 'Sửa lỗi gõ Telex'],
    ['kham trai tuyen', 'khám trái tuyến', 'So khớp không dấu'],
    ['côn ty, hếc hạn', 'công ty, hết hạn', 'Mã phát âm: gộp phụ âm hay nhầm (tr/ch, n/l…)'],
    ['bao hiem y tes', 'bảo hiểm y tế', 'So gần đúng (tỷ lệ giống chuỗi)'],
    ['lạc mất thẻ', 'giữ nguyên "lạc mất" (không đổi thành "lác mắt")', 'Chữ có thật đã gõ dấu thì không sửa'],
], size=15, cao=0.55)
chu(s, 0.6, 5.65, 12.1, 1.0, [[('Nguyên lý: ', {'dam': True}),
                              ('so khớp từ chặt đến lỏng: đúng nguyên văn → không dấu → cùng mã phát âm → gần đúng. '
                               'Khớp càng lỏng thì càng xếp sau.', {})]], size=15)
nguon(s, 'Dòng cuối là lỗi phát hiện ở vòng cải tiến 3: "viện thì" từng bị khớp thành "viễn thị".')
ghi_chu(s, 'Người dân gõ rất đa dạng. Hệ thống so khớp từ chặt đến lỏng. Dòng cuối là một lỗi nhóm tìm ra khi phân tích câu sai.')

# ---------------------------------------------------------------- 5a. Chuẩn hóa: ví dụ chạy thật
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Chuẩn hóa và tìm từ khóa: 3 câu chạy thật trên hệ thống', 4)
vet(s, 0.6, 1.4, 6.0, 2.55, [
    '"sv co dc bhyt ko"',
    '  sv  → sinh viên   (viết tắt)',
    '  dc  → được        (viết tắt)',
    '  ko  → không       (viết tắt)',
    '  từ khóa: "sinh viên" → học sinh, sinh viên',
    '           kiểu khớp: đúng, IDF 0,71'], tieu='① Bung chữ viết tắt')
vet(s, 6.7, 1.4, 6.0, 2.55, [
    '"baor hieemr y tees het han thi sao"',
    '  baor → bảo  ·  hieemr → hiểm  ·  tees → tế',
    '  (quên bật bộ gõ, gõ Telex thô)',
    '  từ khóa: "het han" → thẻ hết hạn',
    '           kiểu khớp: không dấu, IDF 0,80',
    '  kết quả: Điều 16 Khoản 4 (thẻ hết hạn)'], tieu='② Sửa lỗi gõ Telex + khớp không dấu')
vet(s, 0.6, 4.1, 6.0, 2.7, [
    '"côn ty có phải đóng bhyt cho nhân viên không"',
    '  "côn ty" là chữ có thật nhưng sai phụ âm cuối',
    '  mã phát âm: côn ty ≡ công ty (ng/n cùng mã)',
    '  → người sử dụng lao động  (đồng âm, IDF 0,45)',
    '  "nhân viên" → người lao động (đúng)',
    '  kết quả: Điều 13 Khoản 1 (mức đóng)'], tieu='③ Khớp đồng âm (nhầm phụ âm)')
bang(s, 6.7, 4.1, 6.0, [1.6, 2.6, 1.8], [
    ['Thứ tự khớp', 'Ví dụ', 'Ưu tiên'],
    ['1. Đúng nguyên văn', 'sinh viên', 'cao nhất'],
    ['2. Không dấu', 'kham trai tuyen', ''],
    ['3. Đồng âm', 'côn ty, hếc hạn', ''],
    ['4. Gần đúng (≥ 85%)', 'bao hiem y tes', 'thấp nhất'],
], size=12.5, cao=0.52)
nguon(s, 'Ví dụ in từ hàm tra_cuu() của hệ thống (tra_cuu/xu_ly_cau.py). Mã phát âm: tr/ch, gi/r/v → d, x → s, n/l; cuối ng/nh → n, c/ch → t; giữ riêng "đ".')
ghi_chu(s, 'Ba câu này được chạy thật. Câu 1 bung chữ viết tắt, câu 2 sửa lỗi gõ Telex, câu 3 dùng mã phát âm để nhận "côn ty" là "công ty".')

# ---------------------------------------------------------------- 6. Bước 5 mạng
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bước 5: mạng ngữ nghĩa và lan truyền kích hoạt', 5)
anh(s, 'w_sodo5.png', 0.5, 1.4, w=7.9)
x0 = 8.7
chu(s, x0, 1.45, 4.1, 5.2, [
    [('Nguyên lý', {'dam': True, 'mau': TEAL, 'size': 18})],
    '① Từ khóa có trong câu được kích hoạt mức 1.',
    '② Kích hoạt lan 1 bước sang từ khóa liên quan, mức 0,02.',
    '③ Mỗi Khoản cộng điểm từ các từ khóa trỏ tới nó, nhân độ đặc trưng IDF.',
    [('Vì sao IDF: ', {'dam': True}), ('"bảo hiểm" có ở gần mọi Khoản nên ít giá trị; "khám trái tuyến" hiếm nên đặc trưng.', {})],
    [('Ví dụ: ', {'dam': True}), ('"sinh viên khám trái tuyến ở bệnh viện tỉnh…" → Điều 22 Khoản 4 đứng đầu.', {})],
], size=15, cach=9)
nguon(s, 'Quillian 1968; Collins & Loftus 1975; Crestani 1997 (lan truyền có giới hạn); Spärck Jones 1972 (IDF). Hệ số lan 0,02 chọn bằng khảo sát.')
ghi_chu(s, 'Đây là trái tim của hệ thống. Hình bên trái là sơ đồ web vẽ cho từng câu hỏi: câu hỏi kích hoạt từ khóa, '
           'lan sang từ khóa liên quan, rồi dồn điểm về các Khoản.')

# ---------------------------------------------------------------- 6a. Lan truyền: chạy tay một câu
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Chạy tay lan truyền: "sinh vien co phai mua bhyt ko"', 5)
bang(s, 0.6, 1.4, 6.3, [1.5, 4.8], [
    ['Bước', 'Kết quả thật của hệ thống'],
    ['Chuẩn hóa', '"ko" → không'],
    ['Từ khóa (mức 1)', '"sinh vien" → học sinh, sinh viên (IDF 0,71)\n"co phai mua" → đối tượng tham gia (IDF 0,52)'],
    ['Lan 1 bước (0,02)', 'mức đóng, thẻ BHYT, người nước ngoài, BHYT toàn dân, cơ sở giáo dục, ngân sách hỗ trợ mức đóng'],
    ['Cộng điểm Khoản', '12.4 nhận điểm từ cả 2 từ khóa + đường lan "học sinh, sinh viên → ngân sách hỗ trợ mức đóng"'],
    ['Xếp hạng', '12.4: 1,87 · 12.3: 1,00 · 7b.3: 0,96'],
], size=13, cao=0.72)
anh(s, 'w_cat_sodo.png', 7.1, 1.4, w=5.6)
chu(s, 7.1, 5.05, 5.6, 0.4, 'Sơ đồ web vẽ cho chính câu này: cam = từ khóa, vàng = lan truyền, xanh = Khoản được chọn',
    size=11, mau=MUTED, nghieng=True)
hop(s, 0.6, 5.85, 12.1, 0.95, LIGHT)
chu(s, 0.85, 5.9, 11.6, 0.85, [
    [('IDF = ln(N/n) / ln N: ', {'dam': True}),
     ('"thẻ bảo hiểm y tế" có ở nhiều Khoản → IDF 0,34; "tiêm botox" chỉ ở 1 chỗ → IDF 1,0. ', {}),
     ('Từ khóa càng hiếm càng quyết định kết quả.', {'dam': True, 'mau': TEAL})],
    [('Vì sao lan chỉ 0,02: ', {'dam': True}), ('lan mạnh (0,5) kéo cả Khoản không liên quan, dev tụt còn 90,7% top-3 (xem bảng khảo sát).', {})]],
    size=14)
ghi_chu(s, 'Đây là ví dụ chạy tay đầy đủ cho một câu. Mọi con số trên slide là số máy in ra, không phải số minh họa.')

# ---------------------------------------------------------------- 7. Bước 6 kỹ thuật bổ trợ
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bước 6: bốn kỹ thuật bổ trợ khi chấm điểm', 6)
bang(s, 0.6, 1.45, 12.1, [2.6, 3.0, 4.3, 2.2], [
    ['Kỹ thuật', 'Giải quyết vướng mắc', 'Ví dụ', 'Nguồn'],
    ['Khớp chữ BM25 + từ đồng nghĩa', 'Khoản đúng không chứa từ khóa nào của từ điển', '"công ty" → "người sử dụng lao động"',
     'Robertson & Walker 1994'],
    ['Phân loại kiểu câu trả lời', 'Đúng Điều nhưng sai Khoản', '"do ai quy định" → ưu tiên Khoản có "Chính phủ quy định"',
     'Li & Roth 2002'],
    ['Khung câu hỏi (frame)', 'Cách hỏi bị tính như nội dung', '"[botox] có được bảo hiểm trả không" → khung hỏi chi trả',
     'Minsky 1975'],
    ['Ngoại lệ thắng quy định chung', 'Điều 21 (được hưởng) lấn Điều 23 (không được hưởng)',
     'botox là dịch vụ thẩm mỹ → ưu tiên Điều 23 Khoản 6', 'McDermott & Forgy 1978'],
], size=14, cao=0.72)
hop(s, 0.6, 5.35, 12.1, 1.3, LIGHT)
chu(s, 0.85, 5.45, 11.6, 1.1, [
    [('Công thức: ', {'dam': True}), ('Điểm Khoản = Σ(kích hoạt × IDF) + 0,8 × BM25 + 0,2 × đúng loại + 1,0 × đúng khung + 0,5 × ngoại lệ', {})],
    [('Mọi hệ số chọn bằng kiểm định chéo 5 phần (5-fold): ', {'dam': True}),
     ('chọn trên 4 phần dev, đo trên phần còn lại (Stone 1974; Kohavi 1995).', {})]], size=15)
ghi_chu(s, 'Ngoài mạng ngữ nghĩa, nhóm bổ sung 4 kỹ thuật, mỗi cái nhắm một loại lỗi cụ thể và đều có nguồn. '
           'Hệ số không tự đặt mà chọn bằng 5-fold.')

# ---------------------------------------------------------------- 7a. Kỹ thuật bổ trợ: ví dụ chạy thật
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bốn kỹ thuật bổ trợ: mỗi kỹ thuật một câu chạy thật', 6)
vd = [
    ('Từ đồng nghĩa + BM25', '"côn ty có phải đóng bhyt cho nhân viên không"',
     ['công ty → người sử dụng lao động', 'nhân viên → người lao động'],
     'Hệ thống: 13.1 (mức đóng) ✔', 'Ctrl+F: 12.1 (đối tượng)'),
    ('Phân loại kiểu câu trả lời', '"ai quy định mức đóng bhyt"',
     ['loại: hỏi cơ quan quy định', '→ ưu tiên Khoản có "Chính phủ quy định"'],
     'Hệ thống: 13.7 (2,85 điểm) ✔', 'Ctrl+F: 1.1 (phạm vi điều chỉnh)'),
    ('Khung câu hỏi', '"tiêm botox có được bảo hiểm trả không"',
     ['khung: hỏi có được chi trả → Điều 21/22/23', '"có được bảo hiểm trả" là cách hỏi → giảm 0,5'],
     'Không để cách hỏi kéo về Điều 21', ''),
    ('Ngoại lệ thắng quy định chung', '(cùng câu botox)',
     ['botox là con (is-a) của "dịch vụ thẩm mỹ"', 'thuộc Điều 23 → cộng 0,5'],
     'Hệ thống: 23.6 (2,51) > 21.1 (1,56) ✔', 'Kết luận: "Không. BHYT không chi trả."'),
]
for i, (td, cau, buoc_, kq, ss) in enumerate(vd):
    x, y = 0.6 + (i % 2) * 6.1, 1.4 + (i // 2) * 2.75
    hop(s, x, y, 5.95, 2.6, LIGHT if i < 3 else 'FBEDE4')
    chu(s, x + 0.2, y + 0.1, 5.6, 0.4, td, size=16, mau=DARK, dam=True, font=FH)
    chu(s, x + 0.2, y + 0.52, 5.6, 0.4, cau, size=13, mau=ACCENT, nghieng=True)
    chu(s, x + 0.2, y + 0.92, 5.6, 0.8, buoc_, size=13, font='Consolas', cach=2)
    chu(s, x + 0.2, y + 1.75, 5.6, 0.8, [[(kq, {'dam': True, 'mau': TEAL})], ss], size=13.5, cach=2)
nguon(s, 'Robertson & Walker 1994 (BM25); Li & Roth 2002 (loại câu hỏi); Minsky 1975 (khung); McDermott & Forgy 1978 (specificity); Quillian 1968 (is-a).')
ghi_chu(s, 'Mỗi kỹ thuật bổ trợ giải một loại lỗi. Cả 4 ví dụ đều là kết quả chạy thật; cột Ctrl+F cho thấy nếu chỉ đếm chữ trùng thì sai.')

# ---------------------------------------------------------------- 7b. Khảo sát hệ số
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Các hệ số được chọn thế nào: khảo sát và 5-fold', 6)
bang(s, 0.6, 1.4, 3.9, [1.6, 2.3], [
    ['HE_SO_LAN', 'Dev top-1 / top-3'],
    ['0', '83,1 / 95,5'], ['0,02 ✔', '83,0 / 95,8'], ['0,05', '82,1 / 95,4'],
    ['0,1', '82,1 / 95,1'], ['0,2', '78,9 / 95,0'], ['0,5', '64,6 / 90,7'],
], size=13, cao=0.48)
bang(s, 4.7, 1.4, 3.9, [1.6, 2.3], [
    ['HE_SO_PHU', 'Dev top-1 / top-3'],
    ['1,0', '67,7 / 92,1'], ['0,5', '77,9 / 94,6'], ['0,3', '78,3 / 94,9'],
    ['0,2 ✔', '78,9 / 95,0'], ['0,1', '78,2 / 94,9'], ['0', '77,4 / 95,0'],
], size=13, cao=0.48)
bang(s, 8.8, 1.4, 3.9, [2.4, 1.5], [
    ['5-fold (dev 5.085 câu)', 'Top-1/3'],
    ['Không khung, không ngoại lệ', '71,7 / 86,6'], ['Chỉ ngoại lệ 0,5', '71,9 / 86,8'],
    ['Khung 1,0', '73,1 / 87,2'], ['Khung + giảm 0,5 + ngoại lệ ✔', '73,3 / 87,4'],
], size=12.5, cao=0.6)
hop(s, 0.6, 5.0, 12.1, 1.75, LIGHT)
chu(s, 0.85, 5.08, 11.6, 1.6, [
    [('Cách đọc: ', {'dam': True}), ('mỗi hàng là một lần chạy toàn bộ dev với giá trị đó. Chọn giá trị tốt và ổn định, không chọn đỉnh cao nhất.', {})],
    [('5-fold: ', {'dam': True}), ('chia dev 5 phần theo câu gốc; chọn hệ số trên 4 phần, đo trên phần còn lại; lặp 5 lần. '
                                    'Trọng số BM25 0,8 được chọn 5/5 lần; khung và loại câu hỏi 4/5 lần.', {})],
    [('Bài học: ', {'dam': True, 'mau': ACCENT}), ('các hệ số ảnh hưởng lẫn nhau; đổi một hệ số thì phải khảo sát lại hệ số khác.', {})]],
    size=14, cach=6)
nguon(s, 'Hai bảng trái: khảo sát trên dev 2.403 câu (vòng 10–11). Bảng phải: 36 cấu hình 5-fold, vòng 4. Stone 1974; Kohavi 1995.')
ghi_chu(s, 'Các con số không lấy từ tài liệu đều được chọn bằng khảo sát có bảng số liệu, không đặt cảm tính.')

# ---------------------------------------------------------------- 8. Bước 7 suy diễn
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bước 7: suy diễn tiến và lùi trên luật NẾU–THÌ', 7)
chu(s, 0.6, 1.45, 5.6, 5.2, [
    [('Suy diễn tiến', {'dam': True, 'mau': TEAL, 'size': 18})],
    'Rút sự kiện từ câu: sinh viên, khám trái tuyến, nội trú, bệnh viện cấp chuyên sâu.',
    'R29: sinh viên → mức hưởng 80%',
    'R40: trái tuyến + nội trú + cấp chuyên sâu → 40%',
    'R41: 80% × 40% → quỹ trả 32%',
    [('Suy diễn lùi', {'dam': True, 'mau': TEAL, 'size': 18})],
    'Thiếu thông tin thì hỏi lại: "Đây có phải cấp cứu không?", "Có bệnh hiểm nghèo không?"',
    [('Vì sao: ', {'dam': True}), ('câu hỏi "được trả bao nhiêu %" không có sẵn trong một Khoản; phải ghép nhiều quy định.', {})],
], size=15, cach=8)
anh(s, 'w_5c_tuvan.png', 6.6, 1.4, h=5.4)
nguon(s, 'Russell & Norvig 2021, chương 7–9 (suy diễn tiến, suy diễn lùi).')
ghi_chu(s, 'Với câu hỏi về mức hưởng, hệ thống dùng luật NẾU–THÌ. Suy diễn tiến ghép các luật ra 32%. '
           'Nếu thiếu thông tin, suy diễn lùi hỏi lại người dùng.')

# ---------------------------------------------------------------- 8a. Suy diễn: chuỗi luật thật
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Suy diễn: chuỗi luật thật cho một câu hỏi tính tiền', 7)
cau_hoi(s, 1.35, '"sv kham trai tuyen o benh vien tinh, nam vien het 10 trieu thi bhyt tra bn"')
bang(s, 0.6, 2.15, 7.0, [1.1, 4.4, 1.5], [
    ['Luật', 'NẾU … THÌ …', 'Căn cứ'],
    ['Sự kiện', 'đối tượng = sinh viên · đúng tuyến = không · nội trú · cấp chuyên sâu', 'rút từ câu'],
    ['R07', 'sinh viên → nhóm được ngân sách hỗ trợ mức đóng', '12.4'],
    ['R29', 'sinh viên → mức hưởng = 80%', '22.1 e'],
    ['R40', 'trái tuyến + cấp chuyên sâu + nội trú → tỷ lệ = 40%', '22.4 g'],
    ['R41', 'được trả = mức hưởng × tỷ lệ = 80% × 40% = 32%', '22.1; 22.4'],
], size=13, cao=0.6)
anh(s, 'w_cat_hoilai.png', 7.8, 2.15, w=4.9)
chu(s, 7.8, 4.15, 4.9, 1.2, [[('Suy diễn lùi: ', {'dam': True, 'mau': TEAL}),
    ('mục tiêu "BHYT trả bao nhiêu" còn thiếu sự kiện "cấp cứu?", nên web hỏi lại trước khi kết luận (ảnh chụp thật).', {})]], size=13)
hop(s, 0.6, 6.0, 12.1, 0.8, LIGHT)
chu(s, 0.85, 6.03, 11.6, 0.74, [[('Kết quả: ', {'dam': True}), ('nếu không cấp cứu, quỹ trả 32% × 10 triệu = 3,2 triệu đồng. ', {}),
    ('Mỗi bước đều ghi căn cứ Khoản, nên người dùng kiểm tra lại được.', {'mau': TEAL, 'dam': True})]], size=15, giua=True)
nguon(s, 'Chuỗi R07 → R29 → R40 → R41 in từ suy_dien() của hệ thống. Russell & Norvig 2021, ch. 7–9.')
ghi_chu(s, 'Ví dụ suy diễn đầy đủ. Suy diễn tiến ghép 4 luật ra 32%. Suy diễn lùi phát hiện còn thiếu thông tin cấp cứu nên hỏi lại.')

# ---------------------------------------------------------------- 8b. Mức đóng theo lương
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Suy diễn mức đóng: "lương 8 triệu đóng BHYT bao nhiêu?"', 7)
anh(s, 'w_cat_mucdong.png', 0.6, 1.4, w=7.2)
chu(s, 8.1, 1.45, 4.6, 5.3, [
    [('Lỗi cũ', {'dam': True, 'mau': ACCENT, 'size': 17})],
    'Câu có "bao nhiêu" + số tiền nên máy tưởng hỏi "BHYT trả bao nhiêu", trả lời 80%.',
    [('Cách sửa', {'dam': True, 'mau': TEAL, 'size': 17})],
    'Câu có "đóng / trừ lương" → mục tiêu suy diễn là mức đóng.',
    'Có "lương" → người đi làm (Điều 12.1) → cùng đóng (R09) → tối đa 6%, NLĐ 1/3 (R15, Điều 13.1).',
    [('Tính: ', {'dam': True}), ('4,5% × 8.000.000 = 360.000 đ; người lao động 1/3 = 120.000 đ/tháng.', {})],
], size=14, cach=8)
nguon(s, 'Luật chỉ ghi "tối đa 6%"; tỷ lệ 4,5% theo Nghị định 146/2018/NĐ-CP Điều 7 (nhóm cần kiểm tra văn bản còn hiệu lực).')
ghi_chu(s, 'Lỗi này do người dùng thử phát hiện. Sau khi sửa, hệ thống nhận ra câu hỏi mức đóng và tính ra số tiền cụ thể.')

# ---------------------------------------------------------------- 9. Bước 8 web
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Bước 8: trang web tra cứu', 8)
anh(s, 'web_moi.png', 0.6, 1.35, h=5.45)
chu(s, 8.95, 1.45, 3.8, 5.2, [
    [('4 chức năng', {'dam': True, 'mau': TEAL, 'size': 18})],
    'Hỏi đáp: gõ câu hỏi tự do',
    'Tư vấn quyền lợi: hỏi lại khi thiếu thông tin',
    'Tra theo Điều / từ khóa',
    'Kết quả đánh giá',
    [('Minh bạch: ', {'dam': True}), ('mỗi câu trả lời kèm sơ đồ lan truyền và lý do chọn Khoản.', {})],
    [('Công nghệ: ', {'dam': True}), ('Python, Streamlit; dữ liệu trong 4 file Excel.', {})],
], size=15, cach=9)
ghi_chu(s, 'Phần demo trực tiếp: gõ vài câu hỏi không dấu, câu đời thường, câu ngoài lĩnh vực.')

# ---------------------------------------------------------------- 9a. Kết luận: ví dụ chạy thật
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Phần Kết luận: trả lời thẳng điều người hỏi muốn biết', 8)
bang(s, 0.6, 1.4, 12.1, [3.4, 2.4, 6.3], [
    ['Câu hỏi (chạy thật)', 'Quy tắc dùng', 'Kết luận hệ thống đưa ra'],
    ['con tôi 3 tuổi có được miễn phí bhyt không', 'Suy ra nhóm tham gia (R01, R12)',
     'Có, được miễn phí. Nhóm này do ngân sách nhà nước đóng toàn bộ (Điều 12.3, 13.3).'],
    ['côn ty có phải đóng bhyt cho nhân viên không', 'Suy ra nhóm (R09, R15)',
     'Không miễn phí. Công ty đóng 2/3, người lao động đóng 1/3 (trừ vào lương) (Điều 13.1).'],
    ['tôi làm mất thẻ BHYT, phải đi làm lại ở đâu', 'Hỏi "ở đâu" → tìm nơi giải quyết',
     'Nơi giải quyết: Cơ quan bảo hiểm xã hội. Trong 7 ngày làm việc phải cấp lại thẻ (Điều 18.3).'],
    ['tiêm botox có được bảo hiểm trả không', 'Khung chi trả + Điều 23', 'Không. Đây là trường hợp BHYT không chi trả (Điều 23.6).'],
    ['ai quy định mức đóng bhyt', 'Loại câu hỏi "ai quy định"', 'Chính phủ quy định cụ thể mức đóng, mức hỗ trợ đóng (Điều 13.7).'],
    ['mũ bảo hiểm loại nào tốt', 'Không có từ khóa BHYT', 'Báo câu hỏi không thuộc Luật BHYT, không đoán bừa.'],
], size=12.5, cao=0.62)
hop(s, 0.6, 5.95, 12.1, 0.85, LIGHT)
chu(s, 0.85, 5.98, 11.6, 0.8, [[('Thứ tự ưu tiên: ', {'dam': True}),
    ('kết quả suy diễn → khung chi trả (Điều 23 "Không", Điều 21/22 "Có") → hỏi miễn phí → câu mẫu → câu lời thường của Khoản. ', {}),
    ('Dẫn chiếu: ', {'dam': True}), ('52 Khoản nhắc "khoản X Điều Y"; web cho bấm xem ngay.', {})]], size=13.5, giua=True)
ghi_chu(s, 'Sáu câu chạy thật cho thấy phần Kết luận trả lời đúng ý câu hỏi, có căn cứ. Câu cuối cho thấy hệ thống biết từ chối.')

# ---------------------------------------------------------------- 9b. Ví dụ luồng xử lý 1 câu hỏi thật
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Ví dụ: một câu hỏi thật đi qua hệ thống')
hop(s, 0.6, 1.35, 12.1, 0.75, DARK)
chu(s, 0.85, 1.38, 11.6, 0.7, [[('Câu hỏi thật: ', {'dam': True, 'mau': '8FD3C9'}),
                               ('"Em đăng ký khám ở tỉnh này nhưng đi làm ở thành phố khác bị bệnh, khám ở đó có được hưởng BHYT không?"', {})]],
    size=16, mau=WHITE, giua=True)
luong = [('Chuẩn hóa', 'Đưa về chữ thường,\nbỏ dấu câu, tách chữ'),
         ('Tìm từ khóa', '"đi làm" → người lao động\n(lan sang: mức đóng, công đoàn…)'),
         ('Nhận diện khung', '"có được hưởng BHYT không"\n→ khung hỏi chi trả: Điều 21, 22, 23'),
         ('Chấm điểm', 'BM25: Khoản 22.3 khớp 76%\n+ thưởng đúng khung 1,0'),
         ('Kết quả', 'Điều 22 Khoản 3: khám nơi tạm trú\nmới vẫn được quỹ thanh toán')]
for i, (a, b) in enumerate(luong):
    x = 0.6 + i * 2.45
    hop(s, x, 2.4, 2.2, 2.35, LIGHT if i < 4 else 'FBEDE4')
    tron(s, x + 0.15, 2.55, 0.5, i + 1, TEAL if i < 4 else ACCENT, size=15)
    chu(s, x + 0.15, 3.1, 1.95, 0.45, a, size=16, mau=DARK, dam=True, font=FH)
    chu(s, x + 0.15, 3.55, 1.95, 1.2, b, size=12.5, mau=TEXT)
bang(s, 0.6, 5.0, 12.1, [3.2, 4.2, 4.7], [
    ['', 'Chưa có khung câu hỏi (vòng 3)', 'Có khung câu hỏi (vòng 4)'],
    ['Câu trả lời đầu tiên', 'Điều 12 Khoản 1 – đối tượng tham gia (SAI)', 'Điều 22 Khoản 3 – mức hưởng khi đổi nơi tạm trú (ĐÚNG)'],
    ['Vì sao', '"đi làm" kéo về nhóm người lao động', 'khung cho biết đây là câu hỏi chuyện được hưởng'],
], size=13, cao=0.5)
ghi_chu(s, 'Ví dụ một câu hỏi thật thu thập từ trang hỏi đáp của BHXH. Trước khi có khung câu hỏi, từ "đi làm" kéo câu trả lời '
           'về Điều 12. Khi nhận ra khung "có được hưởng không", hệ thống chỉ xét các Điều về quyền lợi và chọn đúng Điều 22 Khoản 3.')

# ---------------------------------------------------------------- 9c. Cấu trúc project
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Cấu trúc project')
cay = [('ChuongTrinh/', 'Thư mục gốc', DARK),
       ('app.py', 'Trang web Streamlit: 4 chức năng, sơ đồ lan truyền', TEAL),
       ('du_lieu/', 'Cơ sở tri thức (4 file Excel) + bộ câu dev/test + kết quả chấm', TEAL),
       ('tra_cuu/', 'Động cơ suy diễn (package Python)', TEAL),
       ('cong_cu/', 'Công cụ tạo dữ liệu, sinh biến thể, chấm điểm', TEAL),
       ('README.md', 'Hướng dẫn cài, chạy; nguồn gốc con số', TEAL),
       ('NHAT_KY_CAI_TIEN.md', 'Nhật ký các vòng cải tiến', TEAL)]
for i, (a, b, m) in enumerate(cay):
    y = 1.45 + i * 0.55
    x = 0.6 if i == 0 else 0.95
    chu(s, x, y, 2.4, 0.5, a, size=13, mau=m, dam=True, font='Consolas')
    chu(s, 3.3 if i else 2.3, y, 2.6 if i else 3.0, 0.55, b, size=12, mau=MUTED)
mod = [['Module trong tra_cuu/', 'Chức năng'],
       ['doc_du_lieu.py', 'Đọc 4 file Excel vào bộ nhớ'],
       ['xu_ly_cau.py', 'Chuẩn hóa câu, tìm từ khóa (không dấu, Telex, đồng âm)'],
       ['mang_ngu_nghia.py', 'Dựng mạng ngữ nghĩa: từ khóa → Khoản, từ khóa → từ liên quan'],
       ['tra_cuu_ngu_nghia.py', 'Bài toán 2: lan truyền kích hoạt + chấm điểm'],
       ['tra_cuu_quy_dinh.py', 'Bài toán 1: tra theo số Điều, Khoản, từ khóa'],
       ['bm25.py · tu_dong_nghia.py', 'Khớp chữ BM25, mở rộng bằng từ đồng nghĩa'],
       ['loai_cau_hoi.py · khung_cau_hoi.py', 'Kiểu câu trả lời; khung câu hỏi và ngoại lệ'],
       ['suy_dien.py · suy_dien_lui.py', 'Suy diễn tiến, suy diễn lùi trên NẾU–THÌ'],
       ['tim_kiem_thuong.py', 'Tìm kiểu Ctrl+F (chỉ để so sánh)'],
       ['ve_mang.py · tra_loi_ngan.py', 'Vẽ sơ đồ lan truyền; câu trả lời ngắn']]
bang(s, 6.1, 1.4, 6.6, [2.75, 3.85], mod, size=11.5, cao=0.44)
hop(s, 0.6, 5.35, 5.2, 1.4, LIGHT)
chu(s, 0.8, 5.42, 4.9, 1.3, [[('4 file tri thức: ', {'dam': True}), ('van_ban.xlsx (Khoản), tu_khoa.xlsx (từ khóa, cung), '
                              'neu_thi.xlsx (luật NẾU–THÌ), cau_hoi.xlsx (câu hỏi mẫu).', {})],
                             [('Sửa tri thức: ', {'dam': True}), ('chỉ cần sửa Excel, không sửa code.', {})]], size=12.5)
ghi_chu(s, 'Project chia 3 phần: dữ liệu tri thức, động cơ suy diễn và công cụ. Tri thức nằm trong Excel nên người không biết code cũng sửa được.')

# ---------------------------------------------------------------- 10. Cách đánh giá
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Đánh giá trung thực: dev, 5-fold và test')
cot3 = [('Dev', f'{D["Số câu"]:,} câu'.replace(',', '.'), 'Dùng để sửa hệ thống và chọn hệ số'),
        ('5-fold', '5 lần thử', 'Chọn hệ số trên 4 phần, đo trên phần còn lại'),
        ('Test 4', f'{SO_TEST:,} câu mới'.replace(',', '.'), 'Viết trước, chạy đúng 1 lần, không sửa theo')]
for i, (a, b, c) in enumerate(cot3):
    x = 0.6 + i * 2.75
    hop(s, x, 1.5, 2.5, 2.4, LIGHT if i < 2 else 'FBEDE4')
    chu(s, x + 0.2, 1.65, 2.1, 0.5, a, size=22, mau=DARK if i < 2 else ACCENT, dam=True, font=FH)
    chu(s, x + 0.2, 2.2, 2.1, 0.45, b, size=16, dam=True)
    chu(s, x + 0.2, 2.7, 2.1, 1.1, c, size=14, mau=MUTED)
chu(s, 0.6, 4.2, 8.0, 2.6, [
    [('Mỗi câu gốc sinh thêm 8 biến thể: ', {'dam': True}),
     ('không dấu, sai dấu, nhầm phụ âm, gõ nhầm phím, lỗi Telex, viết tắt, không dấu + viết tắt, đồng nghĩa.', {})],
    [('Thêm: ', {'dam': True}), ('câu kiểu đời thường, câu hỏi thật của người dân, câu ngoài lĩnh vực.', {})],
    [('Top-1: ', {'dam': True}), ('Khoản đúng nằm ở vị trí đầu tiên.  ', {}),
     ('Top-3: ', {'dam': True}), ('Khoản đúng nằm trong 3 kết quả hiển thị.', {})],
    [('Mốc so sánh: ', {'dam': True}), ('tìm kiếm kiểu Ctrl+F (đếm chữ trùng).', {})],
], size=15, cach=9)
hop(s, 9.05, 1.5, 3.65, 5.3, DARK)
chu(s, 9.3, 1.7, 3.2, 4.9, [
    [('Quy tắc nhóm tự đặt', {'dam': True, 'mau': '8FD3C9', 'size': 18})],
    'Không chỉnh hệ thống theo câu test.',
    'Tập test nào đã bị xem lỗi thì gộp vào dev và làm tập test mới.',
    'Báo cả con số thấp.',
], size=15, mau=WHITE, cach=12)
ghi_chu(s, 'Nhóm tách dev và test. Hệ số chọn bằng 5-fold. Tập test viết trước và chỉ chạy một lần. '
           'Quy tắc quan trọng: tập test đã bị xem lỗi thì không còn là bài kiểm tra.')

# ---------------------------------------------------------------- 10a. Dev và test gồm những gì
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Dev và test gồm những gì, có trung thực không')
bang(s, 0.6, 1.4, 6.0, [3.9, 2.1], [
    ['Dev (dùng để sửa, chọn hệ số)', 'Số câu'],
    ['Bộ câu gốc ban đầu + biến thể', '2.403'], ['Test 1 cũ (đã gộp vào)', '1.019'],
    ['Test 2 cũ (đã gộp vào)', '1.606'], ['Test 3 cũ (đã gộp vào)', '1.157'],
    ['Câu hỏi thật nửa A', '57'], ['Tổng dev', '6.242'],
], size=13, cao=0.5)
bang(s, 6.8, 1.4, 5.9, [3.8, 2.1], [
    ['Test 4 (chạy 1 lần)', 'Số câu'],
    ['49 câu gốc + 8 kiểu biến thể (đồng nghĩa chỉ 33)', '425'],
    ['Câu kiểu đời thường', '35'], ['Câu hỏi thật mới (BHXH VN)', '38'],
    ['Câu ngoài lĩnh vực', '12'], ['Tổng test 4', '510'],
], size=13, cao=0.5)
chu(s, 0.6, 5.05, 6.0, 1.8, [
    [('Làm đúng', {'dam': True, 'mau': TEAL, 'size': 16})],
    'Viết trước, chạy 1 lần, không sửa theo.',
    'Loại câu giống dev ≥ 80% (bỏ 69/170 câu).',
    'Câu thật lấy từ trang hỏi đáp BHXH, chỉ lấy nội dung câu hỏi.'], size=13.5, cach=3)
chu(s, 6.8, 5.05, 5.9, 1.8, [
    [('Giới hạn (nói thật)', {'dam': True, 'mau': ACCENT, 'size': 16})],
    '510 câu nhưng chỉ khoảng 130 câu độc lập.',
    'Câu tự viết do người chỉnh hệ thống viết; đáp án 1 người gán.',
    'Con số tin nhất: câu thật ≈ 42% top-1, 66% top-3.'], size=13.5, cach=3)
ghi_chu(s, 'Bảng trả lời câu hỏi: tổng cộng bao nhiêu câu cho dev, bao nhiêu cho test, và bộ test trung thực đến đâu.')

# ---------------------------------------------------------------- 10b. 8 kiểu biến thể
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Mỗi câu gốc sinh 8 biến thể để thử cách gõ thật')
bang(s, 0.6, 1.4, 12.1, [3.0, 6.3, 2.8], [
    ['Kiểu', 'Câu thật trong bộ dev, sinh từ câu gốc "Sinh viên có bắt buộc tham gia bảo hiểm y tế không?"', 'Cách tạo'],
    ['Không dấu', 'sinh vien co bat buoc tham gia bao hiem y te khong?', 'Tự động'],
    ['Sai dấu thanh', 'Sinh viền có bắt buộc tham giã bảo hiểm y tế không?', 'Tự động'],
    ['Nhầm phụ âm', 'Sinh diên có bắt buộc tham gia bão hiểm y tế không?', 'Tự động'],
    ['Gõ thiếu/thừa/nhầm phím', 'SSinh viên có bắt buộc thm gia bảo hiểm y tế không?', 'Tự động'],
    ['Lỗi gõ Telex', 'sinh vieen có bắt buộc tham gia baor hiểm y tế không?', 'Tự động'],
    ['Viết tắt', 'sv có bb tg bhyt ko', 'Tự động'],
    ['Không dấu + viết tắt', 'sv co bb tg bhyt ko', 'Tự động'],
    ['Từ đồng nghĩa', 'Sinh viên có cần mua bảo hiểm y tế không?', 'Viết tay'],
    ['Đời thường / câu thật / ngoài lĩnh vực', '"Có thẻ ở Hà Nội, chuyển vào Đà Nẵng sống…" · "Mũ bảo hiểm loại nào tốt?"', 'Viết tay / thu thập'],
], size=13, cao=0.5)
nguon(s, 'Công cụ: cong_cu/tao_bien_the.py, cong_cu/tao_tap_test.py (hạt giống ngẫu nhiên cố định để chạy lại ra cùng bộ câu).')
ghi_chu(s, 'Bộ đánh giá không chỉ có câu viết chuẩn mà có đủ các kiểu gõ sai người dân hay gặp.')

# ---------------------------------------------------------------- 11. Câu chuyện: biểu đồ
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Quá trình cải tiến: điểm trên câu hỏi mới tăng dần')
cd = CategoryChartData()
cd.categories = ['Lần 1\n(test 1)', 'Lần 2\n(test 2)', 'Lần 3\n(test 2, kiểm tra lại)', 'Lần 4\n(test 3)', 'Lần 5\n(test 4)']
cd.add_series('Hệ thống – top-3', (71.1, 76.2, 76.0, 77.6, round(T[K3], 1)))
cd.add_series('Ctrl+F – top-3', (55.6, 50.6, 50.6, 50.8, round(T[C3], 1)))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.4), Inches(7.9), Inches(5.3), cd)
ch = gf.chart
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(13)
ch.legend.font.name = FB
for i, m in enumerate((TEAL, 'B8C4C6')):
    ser = ch.series[i]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = rgb(m)
    ser.data_labels.show_value = True
    ser.data_labels.number_format = '0.0'
    ser.data_labels.number_format_is_linked = False
    ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    ser.data_labels.font.size = Pt(13)
    ser.data_labels.font.name = FB
    ser.data_labels.font.color.rgb = rgb(TEXT)
va = ch.value_axis
va.minimum_scale, va.maximum_scale = 0, 100
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb('E2E8E8')
va.tick_labels.font.size = Pt(12)
va.tick_labels.font.color.rgb = rgb(MUTED)
va.format.line.fill.background()
ca = ch.category_axis
ca.tick_labels.font.size = Pt(12)
ca.tick_labels.font.color.rgb = rgb(MUTED)
chu(s, 8.85, 1.5, 3.9, 5.2, [
    [('Đọc biểu đồ', {'dam': True, 'mau': TEAL, 'size': 18})],
    'Mỗi lần đo trên một tập câu hỏi MỚI, nhóm chưa từng dùng để chỉnh.',
    [('Lần 1: ', {'dam': True}), ('dev đạt 95,7% nhưng câu mới chỉ 71,1%: hệ thống bị quá khớp.', {})],
    [('Lần 2–5: ', {'dam': True}), ('sửa đúng quy trình, khoảng cách với Ctrl+F nới rộng.', {})],
    'Tập test mỗi lần khác nhau nên chỉ so sánh tương đối.',
], size=15, cach=9)
ghi_chu(s, 'Đây là câu chuyện chính. Lần đầu dev rất cao nhưng câu mới thấp, nhóm nhận ra mình đã quá khớp. '
           'Từ đó nhóm sửa lại quy trình và mỗi lần đều đo trên tập câu mới.')

# ---------------------------------------------------------------- 12. Vướng mắc → xử lý → kết quả
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Vướng mắc → cách xử lý → kết quả')
bang(s, 0.6, 1.4, 12.1, [0.5, 3.6, 4.6, 3.4], [
    ['#', 'Vướng mắc', 'Cách xử lý', 'Kết quả'],
    ['1', 'Gõ không dấu, viết tắt, Telex', 'Chuẩn hóa nhiều mức, mã phát âm', 'Dev top-3 lên 90,0%'],
    ['2', 'Lan truyền kéo kết quả sai chỗ', 'Khảo sát hệ số lan (0,02); đổi sang IDF chuẩn', 'Dev 95,8%'],
    ['3', 'Câu mới chỉ 71,1%: quá khớp', 'Tách dev/test; gộp test cũ vào dev', 'Quy trình đánh giá trung thực'],
    ['4', 'Từ điển thiếu cách nói', 'BM25, từ đồng nghĩa, loại câu hỏi, 5-fold', 'Test 2: 76,2%'],
    ['5', 'Chưa có câu hỏi thật', 'Thu 115 câu thật, chia nửa A học / nửa B kiểm tra', 'Không tăng (75,7%), nhưng có dữ liệu thật'],
    ['6', 'Cách hỏi bị tính như nội dung', 'Khung câu hỏi + ngoại lệ thắng quy định chung',
     '5-fold +1,5 top-1; test 3: 77,6%'],
    ['7', 'Kết luận chưa trả lời thẳng câu hỏi', 'Ưu tiên luật suy diễn; trả lời ở đâu / bao lâu / cần gì; trích đủ Khoản',
     f'Test 4: {S(T[K3])}%; chấm tay câu thật: đúng 2 → 4 / 38'],
], size=14, cao=0.6)
nguon(s, 'Chi tiết từng vòng: NHAT_KY_CAI_TIEN.md trong thư mục chương trình.')
ghi_chu(s, 'Bảng tóm tắt 7 vướng mắc lớn nhất và cách nhóm xử lý. Dòng 3 là bước ngoặt về phương pháp.')

# ---------------------------------------------------------------- 13. Thử nghiệm không giữ lại
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Những thử nghiệm không giữ lại (và vì sao)')
bang(s, 0.6, 1.4, 12.1, [3.3, 4.6, 4.2], [
    ['Kỹ thuật đã thử', 'Kết quả', 'Quyết định'],
    ['Suy luận dựa trên tình huống (CBR)', 'Câu đời thường tăng, nhưng tổng top-1 giảm 77,4 → 75,3', 'Loại; chỉ dùng để hiển thị'],
    ['Tập trung ý chính câu dài', 'Câu đời thường giảm 66 → 59', 'Loại'],
    ['Gộp xếp hạng (RRF)', 'Top-1 tụt còn 52,1%', 'Loại'],
    ['Mở rộng truy vấn tự động (PRF)', 'Giảm ở mọi mức; 5-fold chọn "tắt" 5/5 lần', 'Loại'],
    ['Sửa khớp đồng âm, bản đầu', 'Chặt quá: nhóm nhầm phụ âm tụt 79,3 → 73,1', 'Nới lại, giữ bản sau'],
], size=14, cao=0.66)
hop(s, 0.6, 5.65, 12.1, 0.95, LIGHT)
chu(s, 0.85, 5.72, 11.6, 0.8, [[('Bài học: ', {'dam': True, 'mau': TEAL}),
                               ('kỹ thuật "nghe hay" có thể làm điểm giảm. Chỉ giữ kỹ thuật mà kiểm định chéo xác nhận có ích.', {})]],
    size=16, giua=True)
nguon(s, 'Aamodt & Plaza 1994 (CBR); Moldovan và cộng sự 2000; Cormack và cộng sự 2009 (RRF); Rocchio 1971 (PRF).')
ghi_chu(s, 'Nhóm cũng ghi lại các thử nghiệm thất bại. Đây là phần nhóm muốn thầy thấy: không chọn kỹ thuật theo cảm tính.')

# ---------------------------------------------------------------- 14. Kết quả cuối
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Kết quả cuối trên test 4 (' + f'{SO_TEST:,}'.replace(',', '.') + ' câu mới, chạy 1 lần)')
stat = [(S(T[K3]) + '%', 'đúng trong top-3', TEAL), (S(T[K1]) + '%', 'đúng ngay câu đầu', TEAL),
        (S(T[C3]) + '%', 'Ctrl+F top-3', '8A9A9E')]
if THAT:
    stat.append((S(THAT[K3]) + '%', f'câu hỏi thật ({THAT["Số câu"]} câu), top-3', ACCENT))
for i, (a, b, m) in enumerate(stat):
    y = 1.45 + i * 1.32
    chu(s, 0.6, y, 2.9, 0.8, a, size=40, mau=m, dam=True, font=FH)
    chu(s, 0.6, y + 0.78, 3.3, 0.45, b, size=14, mau=MUTED)
loai = [k for k in TEST if k != 'TẤT CẢ']
cd = CategoryChartData()
cd.categories = loai
cd.add_series('Hệ thống – top-3', [round(TEST[k][K3], 1) for k in loai])
cd.add_series('Ctrl+F – top-3', [round(TEST[k][C3], 1) for k in loai])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(4.2), Inches(1.3), Inches(8.6), Inches(5.55), cd)
ch = gf.chart
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(12)
for i, m in enumerate((TEAL, 'B8C4C6')):
    ser = ch.series[i]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = rgb(m)
    ser.data_labels.show_value = True
    ser.data_labels.number_format = '0'
    ser.data_labels.number_format_is_linked = False
    ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    ser.data_labels.font.size = Pt(10)
    ser.data_labels.font.color.rgb = rgb(TEXT)
ch.plots[0].gap_width = 60
va = ch.value_axis
va.minimum_scale, va.maximum_scale = 0, 100
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb('E2E8E8')
va.tick_labels.font.size = Pt(11)
va.tick_labels.font.color.rgb = rgb(MUTED)
ca = ch.category_axis
ca.reverse_order = True
ca.tick_labels.font.size = Pt(11)
ca.tick_labels.font.name = 'Calibri'
ca.tick_labels.font.color.rgb = rgb(TEXT)
nguon(s, f'Dev ({D["Số câu"]:,} câu): {S(D[K1])}% / {S(D[K3])}%. 5-fold (dev 5.085 câu): 73,2% / 87,3%. '.replace(',', '.', 1)
      + 'Ngoài lĩnh vực: đúng khi từ chối. Giới hạn: biến thể sinh từ 49 câu gốc, nên chỉ khoảng 130 câu độc lập.')
ghi_chu(s, 'Con số chính thức của nhóm là kết quả trên test 4, chạy một lần.'
           ' Test 3 trước đó đạt 77,6% top-3. So với Ctrl+F, hệ thống hơn rõ ở mọi kiểu câu, '
           'nhất là câu không dấu và câu đời thường. Câu hỏi thật của người dân vẫn là phần khó nhất.')

# ---------------------------------------------------------------- 14a. Vòng 5: Kết luận trả lời thẳng
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Vòng 5: phần Kết luận trả lời thẳng câu hỏi')
bang(s, 0.6, 1.4, 7.4, [2.9, 4.5], [
    ['Người dùng phàn nàn', 'Cách sửa'],
    ['"Lương 8 triệu đóng bao nhiêu?" lại trả lời BHYT chi trả 80%', 'Nhận ra câu hỏi mức đóng; tính 1,5% lương = 120.000 đ/tháng'],
    ['Hỏi "ở đâu" mà không biết đi đâu', 'Tìm trong Khoản nơi giải quyết: "Cơ quan bảo hiểm xã hội"'],
    ['Trích Luật chỉ có câu đầu', 'Trích đủ cả Khoản đã dùng'],
    ['Khoản nhắc "khoản 6, 7 Điều 12" mà không thấy', 'Tự tìm dẫn chiếu, bấm để xem Khoản được nhắc tới'],
    ['Cận nghèo hỏi "miễn phí không" trả lời "Có"', 'Dùng luật suy diễn ra nhóm đóng, không đoán theo chữ'],
], size=13, cao=0.78)
hop(s, 8.3, 1.4, 4.45, 4.75, LIGHT)
chu(s, 8.55, 1.55, 4.0, 4.5, [
    [('Chấm tay câu hỏi thật', {'dam': True, 'mau': TEAL, 'size': 18})],
    'Nhóm đọc từng câu trả lời, chấm Đúng / Một phần / Sai.',
    [('Test 3 (73 câu): ', {'dam': True}), ('đúng 7 → 10, sai 39 → 33', {})],
    [('Test 4 (38 câu): ', {'dam': True}), ('đúng 2 → 4, sai 19 → 19', {})],
    [('Thật thà: ', {'dam': True, 'mau': ACCENT}), ('có tiến bộ nhưng nhỏ; một nửa câu thật vẫn sai vì tìm sai Khoản.', {})],
], size=15, cach=10)
nguon(s, 'Mức đóng 4,5%: Nghị định 146/2018/NĐ-CP, Điều 7. Lương cơ sở 2.340.000 đ: Nghị định 73/2024/NĐ-CP. '
         'Chi tiết: NHAT_KY_CAI_TIEN.md, file cham_tay_ket_luan_test3/4.xlsx.')
ghi_chu(s, 'Vòng 5 nhóm sửa theo phản hồi khi dùng thử web: câu trả lời phải trả lời đúng điều người hỏi muốn biết. '
           'Nhóm chấm tay để kiểm tra. Kết quả có tốt hơn nhưng chưa nhiều, vì lỗi gốc nằm ở bước tìm Khoản.')

# ---------------------------------------------------------------- 14b. Phân tích câu sai
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Phân tích câu sai của test 3: sai ở đâu, do đâu')
cd = CategoryChartData()
cd.categories = ['Sai hẳn Điều', 'Đúng trong top-3,\nkhông đứng đầu', 'Đúng Điều, sai Khoản', 'Không khớp từ khóa', 'Từ chối nhầm']
cd.add_series('Số câu', (50, 28, 25, 4, 2))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.5), Inches(1.75), Inches(4.6), Inches(4.0), cd)
ch = gf.chart
ch.has_title = False
ch.has_legend = False
ser = ch.series[0]
ser.format.fill.solid()
ser.format.fill.fore_color.rgb = rgb(ACCENT)
ser.data_labels.show_value = True
ser.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ser.data_labels.font.size = Pt(12)
ser.data_labels.font.color.rgb = rgb(TEXT)
ch.plots[0].gap_width = 50
va = ch.value_axis
va.visible = False
va.has_major_gridlines = False
va.maximum_scale = 60
ca = ch.category_axis
ca.reverse_order = True
ca.tick_labels.font.size = Pt(11)
ca.tick_labels.font.color.rgb = rgb(TEXT)
ca.format.line.fill.background()
chu(s, 0.6, 1.3, 4.5, 0.45, '109 / 231 câu sai ở câu đầu (gốc, đời thường, câu thật)', size=13, mau=MUTED)
chu(s, 0.6, 5.85, 4.5, 0.9, [[('Câu hỏi thật: ', {'dam': True}), ('43 / 73 câu sai ở câu đầu, khó nhất.', {})]], size=14)
bang(s, 5.4, 1.35, 7.35, [3.0, 4.35], [
    ['Nguyên nhân', 'Ví dụ câu sai'],
    ['"thủ tục" bị hiểu là thủ tục khám bệnh (Điều 28)', '"Thẻ ghi sai giới tính, đổi ở đâu, thủ tục thế nào?" → Điều 28 (đúng: 19)'],
    ['Từ chỉ nhóm người kéo về Điều 12/13', '"Người tự mua BHYT đóng dựa vào mức tiền nào?" → 13.4 (đúng: 14.4)'],
    ['Nhầm đổi nơi tạm trú (22.3) với tự đi trái tuyến (22.4)', '"Có thẻ ở Hà Nội, chuyển vào sống ở Đà Nẵng…" → 22.4'],
    ['Luật ngoại lệ kích hoạt nhầm', '"Công ty đóng chậm nên thẻ tạm dừng, có được hưởng không?" → Điều 23 (đúng: 49.4)'],
    ['Câu thật nhiều ý, cần 2 Khoản', '"Hết hạn thẻ hộ gia đình, đang chờ thẻ thân nhân công an, đóng tự nguyện 3 tháng được không?"'],
    ['Thiếu cách nói', '"bán vé số dạo", "mở shop online"'],
], size=12, cao=0.72)
ghi_chu(s, 'Sau khi chạy test 3 một lần, nhóm phân tích câu sai, không sửa theo. Lỗi chính vẫn là sai Điều. '
           'Nguyên nhân cụ thể: từ "thủ tục" mơ hồ, từ chỉ nhóm người kéo lệch, và câu thật thường hỏi nhiều ý một lúc.')

# ---------------------------------------------------------------- 14c. Phương án tiếp theo
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Phương án thử nghiệm tiếp theo')
bang(s, 0.6, 1.4, 12.1, [3.0, 5.6, 3.5], [
    ['Vấn đề', 'Phương án', 'Kỹ thuật / nguồn'],
    ['"thủ tục" mơ hồ', 'Khung "thủ tục [X]": hỏi thủ tục việc gì thì về Điều của việc đó (17 cấp thẻ, 18 cấp lại, 19 đổi thẻ, 26 đổi nơi khám)',
     'Mở rộng khung câu hỏi (Minsky 1975)'],
    ['Nhóm người kéo lệch', 'Gán vai trò trong khung: nhóm người là chủ thể, không phải nội dung hỏi', 'Ngữ pháp cách (Fillmore 1968)'],
    ['Câu nhiều ý', 'Tách câu thành các ý, mỗi ý trả lời một Khoản', 'Phân rã câu hỏi'],
    ['Thiếu cách nói', 'Dùng vector từ tiếng Việt gợi ý từ gần nghĩa cho người soạn từ điển', 'PhoBERT (Nguyen & Nguyen 2020)'],
], size=14, cao=0.78)
hop(s, 0.6, 5.5, 12.1, 1.15, LIGHT)
chu(s, 0.85, 5.58, 11.6, 1.0, [[('Quy trình giữ nguyên: ', {'dam': True, 'mau': TEAL}),
                               ('test 3 đã gộp vào dev; nhóm đã chạy test 4 (510 câu mới) một lần. '
                                'Các phương án trên vẫn là hướng tiếp theo, đo bằng tập test 5 mới.', {})]], size=15, giua=True)
ghi_chu(s, 'Từ phân tích câu sai, nhóm đề xuất 4 phương án tiếp theo, vẫn trong khung hệ cơ sở tri thức, '
           'và giữ đúng quy trình đánh giá.')

# ---------------------------------------------------------------- 15. Hạn chế, hướng phát triển
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Kết luận')
hop(s, 0.6, 1.45, 5.9, 3.9, 'FBEDE4')
chu(s, 0.85, 1.6, 5.5, 3.7, [
    [('Hạn chế', {'dam': True, 'mau': ACCENT, 'size': 20, 'font': FH})],
    f'Câu hỏi thật còn khó: {S(THAT[K3])}% top-3.',
    'Từ điển do người soạn, chưa phủ hết cách nói.',
    'Hệ dựa trên từ khóa chưa hiểu nghĩa câu như người.',
], size=17, cach=14)
hop(s, 6.8, 1.45, 5.9, 3.9, LIGHT)
chu(s, 7.05, 1.6, 5.5, 3.7, [
    [('Đã làm được', {'dam': True, 'mau': TEAL, 'size': 20, 'font': FH})],
    'Hai bài toán thầy yêu cầu: tra cứu quy định và tra cứu theo ngữ nghĩa.',
    f'Test 4: {S(T[K3])}% top-3, hơn Ctrl+F {S(T[K3] - T[C3])} điểm.',
    'Mỗi câu trả lời có giải thích: sơ đồ lan truyền, luật NẾU–THÌ đã dùng.',
], size=17, cach=14)
hop(s, 0.6, 5.6, 12.1, 1.1, DARK)
chu(s, 0.85, 5.65, 11.6, 1.0, [[('Kết luận: ', {'dam': True, 'mau': '8FD3C9'}),
                               ('hệ cơ sở tri thức trả lời được câu hỏi gõ tự do về Luật BHYT, hơn hẳn Ctrl+F, '
                                'có giải thích từng bước; kết quả được đo trung thực trên câu hỏi mới.', {})]],
    size=16, mau=WHITE, giua=True)
ghi_chu(s, 'Tóm lại: hệ thống làm được 2 bài toán thầy yêu cầu, có giải thích, và nhóm đo kết quả trung thực. '
           'Hướng tiếp theo là kết hợp thêm vector từ để hiểu nghĩa tốt hơn. Cảm ơn thầy và các bạn đã lắng nghe.')

# ---------------------------------------------------------------- 16. Tài liệu
s = prs.slides.add_slide(BLANK)
tieu_de(s, 'Tài liệu tham khảo')
tl = ['Quillian (1968). Semantic memory. In Minsky (Ed.), Semantic Information Processing. MIT Press.',
      'Collins & Loftus (1975). A spreading-activation theory of semantic processing. Psychological Review 82(6).',
      'Crestani (1997). Application of spreading activation techniques in IR. AI Review 11(6).',
      'Spärck Jones (1972). A statistical interpretation of term specificity. J. of Documentation 28(1).',
      'Robertson (2004). Understanding inverse document frequency. J. of Documentation 60(5).',
      'Salton & McGill (1983). Introduction to Modern Information Retrieval. McGraw-Hill.',
      'Robertson & Walker (1994). Simple effective approximations to the 2-Poisson model. SIGIR \'94.',
      'Robertson & Zaragoza (2009). The probabilistic relevance framework: BM25 and beyond. FnTIR 3(4).',
      'Li & Roth (2002). Learning question classifiers. COLING 2002.',
      'Minsky (1975). A framework for representing knowledge. In Winston (Ed.), The Psychology of Computer Vision.',
      'McDermott & Forgy (1978). Production system conflict resolution strategies. In Pattern-Directed Inference Systems.',
      'Russell & Norvig (2021). Artificial Intelligence: A Modern Approach, 4th ed. Pearson.',
      'Stone (1974). Cross-validatory choice and assessment of statistical predictions. JRSS-B 36(2).',
      'Kohavi (1995). A study of cross-validation and bootstrap. IJCAI \'95.',
      'Aamodt & Plaza (1994). Case-based reasoning: foundational issues. AI Communications 7(1).',
      'Moldovan et al. (2000). The structure and performance of an open-domain QA system. ACL 2000.',
      'Cormack, Clarke & Büttcher (2009). Reciprocal rank fusion. SIGIR \'09.',
      'Rocchio (1971). Relevance feedback in information retrieval. In The SMART Retrieval System.',
      'Fillmore (1968). The case for case. In Bach & Harms (Eds.), Universals in Linguistic Theory.',
      'Nguyen & Nguyen (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of EMNLP 2020.']
nua = (len(tl) + 1) // 2
for c in range(2):
    chu(s, 0.6 + c * 6.2, 1.4, 5.95, 5.5, [f'{i + 1 + c * nua}. {t}' for i, t in enumerate(tl[c * nua:(c + 1) * nua])],
        size=12.5, cach=6)
ghi_chu(s, 'Danh sách tài liệu tham khảo.')

# thứ tự: chuyển slide "Cấu trúc project" xuống ngay trước slide "Kết luận" (tìm theo tiêu đề, không theo số)
def _ten(sl):
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            return sh.text_frame.text.strip()
    return ''


ids = prs.slides._sldIdLst
ds = list(ids)
ten = [_ten(sl) for sl in prs.slides]
cau_truc = ds[ten.index('Cấu trúc project')]
ids.remove(cau_truc)
ids.insert(list(ids).index(ds[ten.index('Kết luận')]), cau_truc)
prs.save(RA)
print('Đã ghi', RA)

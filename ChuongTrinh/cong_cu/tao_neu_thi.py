"""Tạo file du_lieu/neu_thi.xlsx lần đầu (hệ luật dẫn NẾU ... THÌ ...).

Sau khi tạo, nhóm SỬA TRỰC TIẾP TRÊN EXCEL. Chạy lại sẽ GHI ĐÈ file.

Sheet "luat":
  ma      mã luật
  neu     các giả thiết, nối bằng VÀ, mỗi giả thiết dạng  thuộc_tính = giá trị
  thi     kết luận dạng  thuộc_tính = giá trị
          (riêng giá trị dạng "a × b" là phép nhân hai tỷ lệ phần trăm của thuộc tính a và b)
  can_cu  Điều/Khoản làm căn cứ
  Luật đứng TRƯỚC được ưu tiên: nếu 2 luật cùng kết luận về 1 thuộc tính thì luật trước thắng.

Sheet "su_kien": cụm từ nào xuất hiện trong câu hỏi thì sinh ra sự kiện nào.
  cum_tu  tên từ khóa trong tu_khoa.xlsx (tự dùng luôn các cách nói khác) hoặc cụm từ bất kỳ, cách nhau bằng ;
  su_kien sự kiện sinh ra, dạng  thuộc_tính = giá trị

Cách chạy:  python cong_cu/tao_neu_thi.py
"""
from pathlib import Path
from openpyxl import Workbook

GOC = Path(__file__).resolve().parent.parent

NHOM_CUNG_DONG = 'nhóm do người sử dụng lao động và người lao động cùng đóng'
NHOM_BHXH = 'nhóm do cơ quan bảo hiểm xã hội đóng'
NHOM_NSNN = 'nhóm do ngân sách nhà nước đóng'
NHOM_HO_TRO = 'nhóm được ngân sách nhà nước hỗ trợ mức đóng'
NHOM_TU_DONG = 'nhóm tự đóng'

DOI_TUONG = [  # (đối tượng, nhóm tham gia, căn cứ nhóm, mức hưởng, căn cứ mức hưởng)
    ('trẻ em dưới 6 tuổi', NHOM_NSNN, '12.3', '100%', '22.1 điểm a'),
    ('hộ nghèo', NHOM_NSNN, '12.3', '100%', '22.1 điểm a'),
    ('người có công với cách mạng', NHOM_NSNN, '12.3', '100%', '22.1 điểm a'),
    ('quân đội, công an', NHOM_NSNN, '12.3', '100%', '22.1 điểm a'),
    ('người hưởng lương hưu', NHOM_BHXH, '12.2', '95%', '22.1 điểm đ'),
    ('hộ cận nghèo', NHOM_HO_TRO, '12.4', '95%', '22.1 điểm đ'),
    ('học sinh, sinh viên', NHOM_HO_TRO, '12.4', '80%', '22.1 điểm e'),
    ('trợ cấp thất nghiệp', NHOM_BHXH, '12.2', '80%', '22.1 điểm e'),
    ('người lao động', NHOM_CUNG_DONG, '12.1', '80%', '22.1 điểm e'),
    ('cán bộ, công chức, viên chức', NHOM_CUNG_DONG, '12.1', '80%', '22.1 điểm e'),
    ('hộ gia đình', NHOM_TU_DONG, '12.5', '80%', '22.1 điểm e'),
]

MUC_DONG = [
    (NHOM_NSNN, 'ngân sách nhà nước đóng toàn bộ, người tham gia không phải đóng', '13.3'),
    (NHOM_HO_TRO, 'tự đóng tối đa 6% mức tham chiếu, ngân sách nhà nước hỗ trợ một phần', '13.3 điểm d'),
    (NHOM_BHXH, 'cơ quan bảo hiểm xã hội đóng', '13.2'),
    (NHOM_CUNG_DONG, 'tối đa 6% tiền lương tháng, người sử dụng lao động đóng 2/3, người lao động đóng 1/3', '13.1'),
    (NHOM_TU_DONG, 'tối đa 6% mức tham chiếu, từ người thứ hai trong hộ được giảm trừ', '13.4; 13.6'),
]

# Luật về nơi khám: luật đứng trước được ưu tiên (giải quyết xung đột theo thứ tự luật)
NOI_KHAM = [
    ('cap_cuu = có', 'ty_le_theo_noi_kham = 100%', '22.5'),
    ('dung_tuyen = không VÀ benh_hiem = có', 'ty_le_theo_noi_kham = 100%', '22.4 điểm a'),
    ('dung_tuyen = có', 'ty_le_theo_noi_kham = 100%', '22.1'),
    ('dung_tuyen = không VÀ cap_co_so = cấp ban đầu', 'ty_le_theo_noi_kham = 100%', '22.4 điểm c'),
    ('dung_tuyen = không VÀ cap_co_so = cấp cơ bản VÀ hinh_thuc = nội trú', 'ty_le_theo_noi_kham = 100%', '22.4 điểm d'),
    ('dung_tuyen = không VÀ cap_co_so = cấp cơ bản VÀ hinh_thuc = ngoại trú', 'ty_le_theo_noi_kham = từ 50% đến 100% (Chính phủ quy định)', '22.4 điểm e'),
    ('dung_tuyen = không VÀ cap_co_so = cấp chuyên sâu VÀ hinh_thuc = nội trú', 'ty_le_theo_noi_kham = 40%', '22.4 điểm g'),
]

SU_KIEN = [(dt, f'doi_tuong = {dt}') for dt, *_ in DOI_TUONG] + [
    ('khám trái tuyến', 'dung_tuyen = không'),
    ('khám đúng tuyến', 'dung_tuyen = có'),
    ('cấp cứu', 'cap_cuu = có'),
    ('nội trú', 'hinh_thuc = nội trú'),
    ('ngoại trú', 'hinh_thuc = ngoại trú'),
    ('cấp chuyên sâu', 'cap_co_so = cấp chuyên sâu'),
    ('cấp cơ bản', 'cap_co_so = cấp cơ bản'),
    ('cấp ban đầu', 'cap_co_so = cấp ban đầu'),
    ('bệnh hiếm, bệnh hiểm nghèo', 'benh_hiem = có'),
    ('lần đầu; mới mua; vừa mua; mới tham gia; mới đóng; lần đầu tiên', 'lan_dau = có'),
]


def main():
    luat = []
    # 1. Đối tượng -> nhóm tham gia
    for dt, nhom, cc, *_ in DOI_TUONG:
        luat.append((f'doi_tuong = {dt}', f'nhom_tham_gia = {nhom}', cc))
    # 2. Nhóm tham gia -> ai đóng, đóng bao nhiêu
    for nhom, md, cc in MUC_DONG:
        luat.append((f'nhom_tham_gia = {nhom}', f'muc_dong = {md}', cc))
    # 3. Nhóm tự đóng / được hỗ trợ, tham gia lần đầu -> thời điểm thẻ có giá trị
    for nhom in (NHOM_HO_TRO, NHOM_TU_DONG):
        luat.append((f'nhom_tham_gia = {nhom} VÀ lan_dau = có',
                     'the_co_gia_tri = sau 30 ngày kể từ ngày đóng đủ tiền', '16.3 điểm c'))
    for nhom in (NHOM_NSNN, NHOM_BHXH, NHOM_CUNG_DONG):
        luat.append((f'nhom_tham_gia = {nhom} VÀ lan_dau = có',
                     'the_co_gia_tri = kể từ ngày đóng bảo hiểm y tế', '16.3 điểm a'))
    # 4. Mức hưởng: khám ở cơ sở cấp ban đầu thì 100% với mọi đối tượng (ưu tiên trước)
    luat.append(('cap_co_so = cấp ban đầu VÀ dung_tuyen = có', 'muc_huong = 100%', '22.1 điểm c'))
    for dt, _, _, mh, cc in DOI_TUONG:
        luat.append((f'doi_tuong = {dt}', f'muc_huong = {mh}', cc))
    # 5. Tỷ lệ theo nơi khám
    luat += NOI_KHAM
    # 6. Số phần trăm thực tế được quỹ trả
    luat.append(('muc_huong = ? VÀ ty_le_theo_noi_kham = ?', 'duoc_tra = muc_huong × ty_le_theo_noi_kham', '22.1; 22.4'))

    wb = Workbook()
    ws = wb.active; ws.title = 'luat'
    ws.append(['ma', 'neu', 'thi', 'can_cu'])
    for i, (neu, thi, cc) in enumerate(luat, 1):
        ws.append([f'R{i:02d}', neu, thi, cc])
    for c, w in zip('ABCD', [6, 80, 80, 16]):
        ws.column_dimensions[c].width = w
    ws2 = wb.create_sheet('su_kien')
    ws2.append(['cum_tu', 'su_kien'])
    for ct, sk in SU_KIEN:
        ws2.append([ct, sk])
    ws2.column_dimensions['A'].width = 60; ws2.column_dimensions['B'].width = 50
    wb.save(GOC / 'du_lieu' / 'neu_thi.xlsx')
    print(f'Đã tạo {len(luat)} luật, {len(SU_KIEN)} dòng sự kiện.')


if __name__ == '__main__':
    main()

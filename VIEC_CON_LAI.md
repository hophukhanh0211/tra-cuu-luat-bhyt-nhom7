# Việc còn lại – cho người làm tiếp

Cập nhật 16/12/2026. Hạn: tổng duyệt 20/12, thuyết trình 21/12, nộp Moodle 24/12 lúc 23:59.

## Đã xong

| Phần | File |
|---|---|
| Chương trình (web Streamlit, cơ sở tri thức, động cơ suy diễn) | `ChuongTrinh/` – xem `ChuongTrinh/README.md` |
| Nhật ký cải tiến, đủ số liệu từng vòng | `ChuongTrinh/NHAT_KY_CAI_TIEN.md` |
| Kết quả test 4 (510 câu mới, chạy 1 lần): 64,5% top-1 / 82,9% top-3 | `ChuongTrinh/du_lieu/ket_qua_test.xlsx` |
| Ảnh chụp màn hình demo | `ChuongTrinh/Demo/` |
| Slide thuyết trình (có ghi chú người nói) | `BaoCao/BaoCao_Nhom7.pptx` (dựng lại bằng `BaoCao/lam_ppt.py`) |
| **Bản nháp** báo cáo Word, đủ 8 chương | `BaoCao/BaoCao_Nhom7_TraCuuBHYT_NHAP.docx` |
| Technical report (bảng các hàm, sinh tự động từ code) | `BaoCao/TechnicalReport_Nhom7.docx` |
| Hướng dẫn sử dụng | `ChuongTrinh/HuongDanSuDung.docx` |

## Cần làm tiếp

Trong file Word, các ô **tô vàng** là chỗ cần điền hoặc kiểm tra.

| # | Việc | Ai | Ghi chú |
|---|---|---|---|
| 1 | Điền họ tên, MSSV vào bìa báo cáo và bảng phân công (Phụ lục) | Nhóm 1 | |
| 2 | Viết mục 2.1: mô hình biểu diễn tri thức theo giáo trình của thầy (Rela-model, Key, Doc) và đối chiếu với cách nhóm tổ chức dữ liệu | Nhóm 1 | Cần giáo trình; máy không tự viết phần này để tránh sai |
| 3 | Mục 4.2: đưa đủ 41 luật NẾU–THÌ (`du_lieu/neu_thi.xlsx`) vào Phụ lục | Nhóm 1 | |
| 4 | Mục 8.2: hoàn thiện tự đánh giá theo 4 tiêu chuẩn | Nhóm 1 | |
| 5 | Kiểm tra Nghị định 146/2018 (tỷ lệ đóng 4,5%) và Nghị định 73/2024 (lương cơ sở 2.340.000 đ) còn hiệu lực | Nhóm 1 | Hai số này **chưa được mở văn bản gốc để kiểm tra** |
| 6 | Tạo mục lục tự động trong Word, xuất PDF | Nhóm 1 | References → Table of Contents |
| 7 | Technical report: điền mô tả cho các hàm còn trống `[ ]` | Nhóm 2 | |
| 8 | Quay clip demo (2–3 phút), dùng "🎬 Kịch bản demo" trên web | Nhóm 2 | |
| 9 | File `DanhSachNhom.xlsx` (Họ tên – MSSV – Lớp) | Nhóm 1 | Thầy yêu cầu |
| 10 | Tập thuyết trình 10 phút theo ghi chú trong PPT | Cả nhóm | |

## Khi thuyết trình, nói thật mấy điểm này

- Test 4 có 510 câu, nhưng các biến thể gõ sai được sinh từ cùng 49 câu gốc. Số câu thực sự độc lập chỉ khoảng 130.
- Test 3 và test 4 khác nhau, nên từ 77,6% lên 82,9% **không** có nghĩa là hệ thống tốt lên 5 điểm.
- Con số đáng tin nhất là **câu hỏi thật của người dân**: khoảng 42% top-1, 66% top-3, gần như không đổi qua test 3 và test 4.
- Muốn đo lại sau khi sửa thì phải làm **tập test 5 mới**, vì test 4 đã bị xem lỗi.

## Chạy chương trình

```bash
cd ChuongTrinh
pip install -r requirements.txt
streamlit run app.py
```

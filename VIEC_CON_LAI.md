# Việc còn lại – cho người làm tiếp

Cập nhật 16/12/2026. Hạn: tổng duyệt 20/12, thuyết trình 21/12, nộp Moodle 24/12 lúc 23:59.

## Đã xong

| Phần | File |
|---|---|
| Chương trình (web Streamlit, cơ sở tri thức, động cơ suy diễn) | `ChuongTrinh/` – xem `ChuongTrinh/README.md` |
| Nhật ký cải tiến, đủ số liệu từng vòng | `ChuongTrinh/NHAT_KY_CAI_TIEN.md` |
| Kết quả test 4 (510 câu mới, chạy 1 lần): 64,5% top-1 / 82,9% top-3 | `ChuongTrinh/du_lieu/ket_qua_test.xlsx` |
| Ảnh chụp màn hình demo | `ChuongTrinh/Demo/` |
| Slide thuyết trình, 31 slide (có ghi chú người nói) | `BaoCao/BaoCao_Nhom7.pptx` |
| Báo cáo Word: bìa, lời cảm ơn, mục lục tự động, 8 chương có tiểu kết, tài liệu tham khảo, Phụ lục A (đủ 41 luật NẾU–THÌ) | `BaoCao/BaoCao_Nhom7_TraCuuBHYT.docx` |
| Technical report: kiến trúc, cấu trúc dữ liệu, mô tả đủ mọi hàm | `BaoCao/TechnicalReport_Nhom7.docx` |
| Hướng dẫn sử dụng | `ChuongTrinh/HuongDanSuDung.docx` |

## Cần làm tiếp

Trong file Word, các ô **tô vàng** là chỗ cần điền hoặc kiểm tra.

| # | Việc | Ai | Ghi chú |
|---|---|---|---|
| 1 | Điền họ tên, MSSV vào bìa báo cáo và bảng phân công (Phụ lục B) | Nhóm 1 | |
| 2 | Mục 4.1: đối chiếu mô hình K = (C, R, Doc, Key, Rules) với Rela-model / Keyphrase–Doc trong giáo trình của thầy | Nhóm 1 | Cần giáo trình; máy không tự viết phần này để tránh sai |
| 3 | Mục 8.2: kiểm tra bảng tự đánh giá theo 4 tiêu chuẩn | Nhóm 1 | Đã có bản đầu |
| 4 | Kiểm tra Nghị định 146/2018 (tỷ lệ đóng 4,5%) và Nghị định 73/2024 (lương cơ sở 2.340.000 đ) còn hiệu lực | Nhóm 1 | Hai số này **chưa được mở văn bản gốc để kiểm tra** |
| 5 | Sau khi sửa Word: chuột phải vào mục lục → Update Field → Update entire table, rồi xuất PDF | Nhóm 1 | |
| 6 | Quay clip demo (2–3 phút), dùng "🎬 Kịch bản demo" trên web | Nhóm 2 | |
| 7 | File `DanhSachNhom.xlsx` (Họ tên – MSSV – Lớp) | Nhóm 1 | Thầy yêu cầu |
| 8 | Tập thuyết trình 10 phút theo ghi chú trong PPT | Cả nhóm | |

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

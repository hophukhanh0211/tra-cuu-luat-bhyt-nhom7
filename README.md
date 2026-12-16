# Hệ thống tra cứu Luật Bảo hiểm y tế – Nhóm 7

Đồ án cuối kỳ môn Trí tuệ nhân tạo, lớp CS106.G11.CN2.TTNT, Trường ĐH Công nghệ Thông tin – ĐHQG TP.HCM.
Giảng viên: PGS.TS. Nguyễn Đình Hiển.

Hệ cơ sở tri thức tra cứu Luật BHYT (văn bản hợp nhất 40/VBHN-VPQH ngày 16/3/2026). Hệ thống dùng
**mạng ngữ nghĩa + lan truyền kích hoạt** để hiểu câu hỏi gõ tự do, và **luật NẾU–THÌ** để tính mức đóng, mức hưởng.

| Thư mục | Nội dung |
|---|---|
| [`ChuongTrinh/`](ChuongTrinh/) | Mã nguồn, cơ sở tri thức (Excel), công cụ chấm điểm, ảnh demo. Xem [README](ChuongTrinh/README.md) |
| [`BaoCao/`](BaoCao/) | Slide thuyết trình, bản nháp báo cáo Word, technical report |
| [`VIEC_CON_LAI.md`](VIEC_CON_LAI.md) | Việc đã xong và việc còn lại cho người làm tiếp |

## Chạy thử

```bash
cd ChuongTrinh
pip install -r requirements.txt
streamlit run app.py
```

## Kết quả chính

Trên tập test 4 (510 câu mới, chạy 1 lần): **64,5% top-1, 82,9% top-3**, hơn tìm kiếm Ctrl+F 32,3 điểm top-3.
Riêng 38 câu hỏi thật của người dân: 42,1% top-1, 65,8% top-3. Chi tiết và giới hạn của cách đánh giá ở
[`ChuongTrinh/NHAT_KY_CAI_TIEN.md`](ChuongTrinh/NHAT_KY_CAI_TIEN.md).

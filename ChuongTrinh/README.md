# Hệ thống tra cứu Luật Bảo hiểm y tế – Nhóm 7

Hệ cơ sở tri thức tra cứu Luật BHYT (văn bản hợp nhất 40/VBHN-VPQH ngày 16/3/2026).
Dùng **mạng ngữ nghĩa + lan truyền kích hoạt** để hiểu câu hỏi và **hệ luật NẾU–THÌ (suy diễn tiến)** để tính mức hưởng.

## Cài đặt và chạy

```bash
pip install -r requirements.txt
streamlit run app.py
```

Trình duyệt mở trang http://localhost:8501. Trang có 2 kiểu tra cứu:
- **Hỏi đáp (hiểu ý câu hỏi):** gõ câu hỏi bình thường, có thể không dấu, sai chính tả, viết tắt.
  Hỏi nhiều câu một lúc thì ngăn bằng dấu "?" hoặc ";". Kết quả chia 2 tab:
  - **Câu trả lời:**
    - 3 Khoản liên quan nhất. Khoản nào nhắc tới Khoản khác thì có nút xem nhanh Khoản đó (`tra_cuu/dan_chieu.py`).
    - Ô **Kết luận** trả lời thẳng câu hỏi (`tra_cuu/ket_luan.py`).
    - **Luật ghi:** trích nguyên văn cả Khoản.
  - **Quy trình xử lý:** các bước chuẩn hóa → tìm từ khóa → lan truyền → khung câu hỏi → chấm điểm (kèm sơ đồ mạng)
    → suy diễn NẾU–THÌ → so sánh với Ctrl+F.

  Thứ tự ưu tiên câu trả lời trong Kết luận:
  1. Kết quả suy diễn NẾU–THÌ, ví dụ tiền phải đóng, % BHYT trả, thẻ có giá trị từ khi nào.
  2. Hỏi "có được chi trả không": Điều 23 thì trả lời "Không", Điều 21/22 thì trả lời "Có" kèm mức trả.
  3. Hỏi "miễn phí / có phải đóng không": suy ra nhóm tham gia từ đối tượng rồi trả lời.
  4. Câu trả lời mẫu cùng căn cứ.
  5. Câu trả lời dễ hiểu soạn cho từng Khoản (`du_lieu/tra_loi_khoan.xlsx`).

  Câu hỏi "ở đâu / bao lâu / giấy tờ gì" thì đưa đúng ý đó lên đầu.
- **Tra theo Điều / từ khóa:** gõ "Điều 22", "Khoản 4 Điều 12" hoặc một từ khóa.

## Thư mục

| Thư mục / file | Nội dung |
|---|---|
| `du_lieu/van_ban.xlsx` | Văn bản luật tách theo Khoản (245 Khoản) |
| `du_lieu/tu_khoa.xlsx` | Từ điển từ khóa = các đỉnh và cung của mạng ngữ nghĩa |
| `du_lieu/neu_thi.xlsx` | Luật NẾU–THÌ (sheet `luat`) và cách rút sự kiện từ câu hỏi (sheet `su_kien`) |
| `du_lieu/cau_hoi.xlsx` | Câu hỏi mẫu có đáp án và căn cứ |
| `du_lieu/cau_hoi_danh_gia.xlsx` | Bộ câu đánh giá (câu gốc + các biến thể sai chính tả, không dấu, viết tắt, đồng nghĩa…) |
| `du_lieu/ket_qua_danh_gia.xlsx` | Kết quả chấm điểm, so sánh với tìm kiếm thường (Ctrl+F) |
| `tra_cuu/` | Mã nguồn: xử lý câu, mạng ngữ nghĩa, tra cứu, suy diễn, vẽ mạng |
| `cong_cu/` | Công cụ tạo dữ liệu và chấm điểm |
| `app.py` | Trang web (Streamlit) |

## Sửa dữ liệu

Sửa trực tiếp các file Excel trong `du_lieu/`, rồi tải lại trang web (nếu web đang chạy thì khởi động lại).
Các file trong `cong_cu/` chỉ dùng để tạo dữ liệu lần đầu; **chạy lại sẽ ghi đè Excel**.

## Chấm điểm

```bash
python cong_cu/tao_bien_the.py   # tạo bộ câu đánh giá
python cong_cu/cham_diem.py      # chấm tập dev, ghi du_lieu/ket_qua_danh_gia.xlsx
python cong_cu/tao_tap_test.py   # tạo tập test (câu mới, không trùng dev)
python cong_cu/cham_diem.py test # chấm tập test, ghi du_lieu/ket_qua_test.xlsx
```

Đánh giá trung thực theo 3 bộ:
- **Dev (6.242 câu):** gồm bộ ban đầu, test 1, test 2, test 3 (đã xem câu sai nên gộp vào) và 57 câu hỏi thật nửa A. Dùng để sửa hệ thống và chọn hệ số bằng 5-fold.
- **Test 3 (1.157 câu mới, có 73 câu hỏi thật của người dân):** viết trước khi chọn hệ số, chỉ chạy **1 lần**. Tỷ lệ dev : test là 81 : 19.
- **Test 4 (510 câu mới, có 38 câu hỏi thật mới):** viết sau cải tiến lần 5 (phần Kết luận, mở rộng từ điển), chỉ chạy **1 lần**. Test 3 đã gộp vào dev.

| Bộ câu | Hệ thống top-1 | Hệ thống top-3 | Ctrl+F top-3 |
|---|---|---|---|
| Dev (6.242 câu, sau khi gộp test 3) | 71,2% | 85,6% | 50,8% |
| Dev cũ (5.085 câu, trước khi gộp test 3) | 73,4% | 87,4% | 50,7% |
| Ước lượng 5-fold trên dev 5.085 câu | 73,2% | 87,3% | – |
| **Test 3** | **61,6%** | **77,6%** | 50,8% |
| Test 3 – riêng câu hỏi thật | 41,1% | 65,8% | 42,5% |
| **Test 4** | **64,5%** | **82,9%** | 50,6% |
| Test 4 – riêng câu hỏi thật | 42,1% | 65,8% | 50,0% |

Test 3 và test 4 khác bộ câu (số lượng, độ khó), nên không so thẳng được với nhau.

**Chấm tay phần Kết luận** trên 38 câu hỏi thật của test 4 (thang Đúng ý / Một phần / Sai):
- Bản cũ (chỉ trích Khoản): 2 / 17 / 19.
- Bản mới (có Kết luận): 4 / 15 / 19.

Phần lớn câu sai là do tìm sai Khoản từ đầu. Chi tiết ở `du_lieu/cham_tay_ket_luan_test4.xlsx`.

Các lần trước: test 1 đạt 71,1% top-3, test 2 đạt 76,2%, test 3 đạt 77,6%. Chi tiết, các thử nghiệm thất bại và phân tích câu sai nằm ở `NHAT_KY_CAI_TIEN.md`.

## Cơ sở lý thuyết và nguồn gốc các con số

Hàm chấm điểm một Khoản:

> **Điểm = Σ (mức kích hoạt × IDF × hệ số chính/phụ) + HE_SO_KHOP × BM25 chuẩn hóa + HE_SO_LOAI × (Khoản đúng loại thông tin câu hỏi cần) + HE_SO_KHUNG × (Khoản thuộc Điều ứng viên của khung câu hỏi) + HE_SO_NGOAI_LE × (Khoản Điều 23 khi hỏi chuyện chi trả)**

(Bản cũ dùng `HE_SO_CHU × tỷ lệ chữ trùng` thay cho BM25. Có thể chuyển lại bằng `CACH_KHOP = ['chu_trung']` để so sánh.)

| Thành phần | Giá trị | Nguồn gốc |
|---|---|---|
| Mạng ngữ nghĩa (đỉnh = khái niệm, cung = quan hệ) | – | Quillian (1968) |
| Lan truyền kích hoạt: đỉnh nguồn kích hoạt 1, lan sang đỉnh kề với mức nhỏ hơn | 1 | Collins & Loftus (1975); Crestani (1997). Đỉnh nguồn = 1 là quy ước thường dùng |
| Giới hạn lan 1 bước, hệ số suy giảm khi lan | HE_SO_LAN = 0,02 | Ý tưởng "constrained spreading activation" (suy giảm + giới hạn khoảng cách) của Crestani (1997). **Con số 0,02 do khảo sát thực nghiệm** |
| Độ đặc trưng = IDF chuẩn hóa ln(N/n)/ln N | N = 242 | Spärck Jones (1972); Robertson (2004) |
| Tỷ lệ chữ trùng giữa câu hỏi và Khoản (bản cũ) | HE_SO_CHU = 0,8 | So khớp theo mức trùng (coordination level matching) trong Salton & McGill (1983). **Trọng số 0,8 do khảo sát** |
| Điểm khớp chữ BM25 cho mọi Khoản (bản mới) | k1 = 1,2; b = 0,75; HE_SO_KHOP = 0,8 | Robertson & Walker (1994); Robertson & Zaragoza (2009). k1 và b là **mặc định của tài liệu**. **Trọng số 0,8 chọn bằng 5-fold** (5/5 lần chọn) |
| Mở rộng câu hỏi bằng từ đồng nghĩa đời thường → luật | khoảng 110 cặp | Query expansion (Salton & McGill 1983). **Bảng do nhóm soạn** theo vốn từ chung |
| Ưu tiên Khoản có đúng loại thông tin câu hỏi cần (ai quy định, bao lâu, %, định nghĩa, hồ sơ, số tiền) | HE_SO_LOAI = 0,2 | Phân loại câu hỏi theo kiểu câu trả lời: Li & Roth (2002). **Mẫu câu do nhóm viết; 0,2 chọn bằng 5-fold** (4/5 lần) |
| Khung câu hỏi: tách cách hỏi khỏi nội dung; từ khóa trong phần khung giảm mức kích hoạt; Điều ứng viên theo tên Điều | HE_SO_TU_KHUNG = 0,5; HE_SO_KHUNG = 1,0 | Minsky (1975). **Mẫu khung do nhóm viết; hệ số chọn bằng 5-fold** (4/5 lần) |
| Ngoại lệ thắng quy định chung (Điều 23 trước Điều 21) | HE_SO_NGOAI_LE = 0,5 | Chiến lược specificity khi giải quyết xung đột luật: McDermott & Forgy (1978). **0,5 chọn bằng 5-fold** |
| Chọn hệ số bằng kiểm định chéo 5 phần | 5 phần | Stone (1974); Kohavi (1995) |
| Khoản gán tay được đủ điểm, Khoản máy tự dò được một phần | HE_SO_PHU = 0,2 | **Nhóm tự đề xuất** sau khi phân tích lỗi; con số do khảo sát |
| Dự phòng khi không có từ khóa: Khoản chứa ≥ 50% chữ của câu | 0,5 | **Nhóm tự đặt** |
| Suy diễn tiến, suy diễn lùi trên luật NẾU–THÌ | – | Russell & Norvig (2021), chương 7–9 |

Các con số không lấy từ tài liệu (0,02; 0,8; 0,2) đều được chọn bằng cách thử nhiều giá trị trên tập dev. Ở bản mới, việc chọn có kiểm định chéo 5 phần: chọn trên 4 phần, đo trên phần còn lại. Bảng khảo sát nằm trong `NHAT_KY_CAI_TIEN.md` và sheet `thu_he_so` của `du_lieu/ket_qua_danh_gia.xlsx`.

### Tài liệu tham khảo
1. Quillian, M. R. (1968). Semantic memory. In M. Minsky (Ed.), *Semantic Information Processing* (pp. 227–270). MIT Press.
2. Collins, A. M., & Loftus, E. F. (1975). A spreading-activation theory of semantic processing. *Psychological Review, 82*(6), 407–428.
3. Crestani, F. (1997). Application of spreading activation techniques in information retrieval. *Artificial Intelligence Review, 11*(6), 453–482.
4. Spärck Jones, K. (1972). A statistical interpretation of term specificity and its application in retrieval. *Journal of Documentation, 28*(1), 11–21.
5. Robertson, S. (2004). Understanding inverse document frequency: On theoretical arguments for IDF. *Journal of Documentation, 60*(5), 503–520.
6. Salton, G., & McGill, M. J. (1983). *Introduction to Modern Information Retrieval*. McGraw-Hill.
7. Russell, S., & Norvig, P. (2021). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
8. Robertson, S. E., & Walker, S. (1994). Some simple effective approximations to the 2-Poisson model for probabilistic weighted retrieval. *Proceedings of SIGIR '94*, 232–241.
9. Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval, 3*(4), 333–389.
10. Li, X., & Roth, D. (2002). Learning question classifiers. *Proceedings of COLING 2002*.
11. Stone, M. (1974). Cross-validatory choice and assessment of statistical predictions. *Journal of the Royal Statistical Society: Series B, 36*(2), 111–147.
12. Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection. *Proceedings of IJCAI '95*, 1137–1143.
13. Minsky, M. (1975). A framework for representing knowledge. In P. H. Winston (Ed.), *The Psychology of Computer Vision* (pp. 211–277). McGraw-Hill.
14. McDermott, J., & Forgy, C. (1978). Production system conflict resolution strategies. In D. A. Waterman & F. Hayes-Roth (Eds.), *Pattern-Directed Inference Systems* (pp. 177–199). Academic Press.

Đã thử nhưng không giữ lại (5-fold cho kết quả kém hơn): suy luận dựa trên tình huống – Aamodt, A., & Plaza, E. (1994), *AI Communications, 7*(1), 39–59; Burke, R. và cộng sự (1997), FAQ Finder, *AI Magazine, 18*(2), 57–66; tập trung ý chính câu hỏi – Moldovan, D. và cộng sự (2000), *ACL 2000*; gộp xếp hạng RRF – Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009), *SIGIR '09*; mở rộng truy vấn bằng phản hồi giả – Rocchio, J. J. (1971), *The SMART Retrieval System*, 313–323.

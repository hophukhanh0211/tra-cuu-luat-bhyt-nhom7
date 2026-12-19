# Nhật ký cải tiến hệ thống (đánh giá → vấn đề → cách xử lý → đánh giá lại)

Chỉ số: **Top-3** = căn cứ đúng nằm trong 3 Khoản trả về; **Top-1** = Khoản đứng đầu đúng.
So sánh với **Ctrl+F** = tìm kiếm thường (chỉ đếm chữ trùng, không từ điển, không sửa chính tả).
Chạy lại: `python cong_cu/tao_bien_the.py` rồi `python cong_cu/cham_diem.py`.

| Vòng | Bộ câu | Thay đổi | Top-1 | Top-3 | Ctrl+F Top-3 |
|---|---|---|---|---|---|
| 1 | 535 câu (108 gốc × 5 kiểu) | Bản đầu tiên | 49,3% | 67,5% | 50,7% |
| 2 | 535 câu | Độ đặc trưng từ khóa + điểm chữ trùng + dự phòng + bổ sung từ điển | 68,4% | 87,5% | 50,7% |
| 3 | **2.403 câu** (265 gốc × 9 kiểu + 108 viết tay) | Bộ câu mới, chưa sửa gì (đo trên câu "chưa từng thấy") | 53,8% | 76,4% | 48,6% |
| 4 | 2.403 câu | Chuẩn hóa (viết tắt, Telex) + bổ sung từ điển vòng 2 + sửa luật khớp không dấu | 63,9% | 86,0% | 48,6% |
| 5 | 2.403 câu | Thử luật "bỏ cụm chồng nhau" → **giảm**, đã bỏ luật này | 63,1% | 85,2% | 48,6% |
| 6 | 2.403 câu | Sửa bước kiểm tra lĩnh vực + đọc "Điều/Khoản" viết sai | 65,2% | 87,7% | 48,9% |
| 7 | 2.403 câu | Thêm từ khóa "loại câu hỏi" (hỏi thời hạn, hồ sơ, định nghĩa) | 66,0% | 88,6% | 48,9% |
| 8 | 2.403 câu | Thêm mức **khớp đồng âm** (côn ty ~ công ty, mứt ~ mức) | 67,0% | 90,0% | 48,9% |
| 9 | 2.403 câu | Bổ sung dữ liệu (tự đóng, giao thẻ, khám từ xa…) | 67,7% | 92,1% | 48,9% |
| 10 | 2.403 câu | Vị trí gán tay ưu tiên hơn vị trí máy tự dò (HE_SO_PHU = 0,2) | 78,9% | 95,0% | 48,9% |
| 11 | 2.403 câu | Khảo sát lại mức lan truyền: HE_SO_LAN 0,2 → 0,02 | 83,0% | 95,8% | 48,9% |
| 12 | 2.403 câu | Đổi độ đặc trưng sang **IDF chuẩn** ln(N/n)/ln N (có nguồn trích dẫn), HE_SO_CHU 0,5 → 0,8 | 83,1% | 95,8% | 48,9% |
| 13 | 2.403 câu | Mã phát âm giữ riêng chữ "đ" (đổi ≠ rơi) | **83,3%** | **95,7%** | 48,9% |

---

## Vòng 1 → 2

**Vấn đề quan sát được**
- Từ khóa chung chung (vd "thẻ bảo hiểm y tế" có ở 37 Khoản, "cơ quan bảo hiểm xã hội" ở 64 Khoản) lấn át từ khóa cụ thể → câu hỏi về đổi thẻ lại ra Điều 1, Điều 2.
- Nhiều câu không có từ khóa nào → "không tìm thấy" (vd "Bảo hiểm y tế chi trả những chi phí nào?").
- Thiếu cách nói: "bị rách", "thu hồi", "có những quyền gì", "đóng bảo hiểm y tế bao nhiêu"…
- Lan truyền mức 0,5 làm kết quả **kém đi** (lan sang nhiều Khoản không liên quan).

**Cách xử lý**
- *Độ đặc trưng* (ý tưởng giống IDF): điểm = mức kích hoạt × 1/(1+ln(số Khoản chứa từ khóa)).
- Cộng 0,5 × tỷ lệ chữ trùng giữa câu hỏi và Khoản (phân biệt Khoản gần bằng điểm).
- Phương án dự phòng: không có từ khóa → xếp hạng theo chữ trùng.
- Bổ sung cách nói khác cho ~30 từ khóa, thêm từ khóa "trách nhiệm của cơ quan BHXH".
- Dò hệ số lan truyền: 0 / 0,2 / 0,3 / 0,5 / 0,7 → chọn **0,2** (gần bằng 0 về tổng thể nhưng tốt hơn ở câu hỏi đời thường).

## Vòng 3 (bộ câu mới, lớn hơn)

- Thêm 157 câu hỏi mẫu theo các chủ đề người dân hay hỏi (trang hỏi đáp BHXH VN, Thư viện pháp luật, Vinmec…).
- Thêm 4 kiểu lỗi: nhầm phụ âm, gõ nhầm phím, lỗi Telex, không dấu + viết tắt; 58 câu đời thường, 50 câu ngoài lĩnh vực.
- Kết quả giảm còn 76,4% → cho thấy từ điển cũ **chưa bao phủ** các cách hỏi mới (đây là con số trung thực nhất về câu "chưa từng thấy").

## Vòng 3 → 4

**Vấn đề**
- Câu viết tắt kiểu chat ("sv", "ko", "dc", "bn") và gõ Telex khi quên bật bộ gõ ("baor hieemr").
- Câu không dấu chỉ đúng 63%: luật "chỉ sửa chữ không có trong từ vựng" quá chặt — "bao", "quan", "xa" là chữ có thật nên "co quan bao hiem xa hoi" không được nhận.
- Sửa nhầm "tham gia bảo hiểm" → "giá bảo hiểm" (mức đóng) trong câu có dấu.

**Cách xử lý**
- Bước 0 – chuẩn hóa: bảng viết tắt (ko→không, sv→sinh viên…) và bộ đổi Telex (hieemr→hiểm).
- Luật sửa mới: chỉ khác dấu mà người dùng gõ không dấu → chấp nhận; sai cả chữ cái → chỉ sửa khi chữ đó (kể cả bỏ dấu) không phải chữ có thật.
- Câu gõ có dấu thì chữ không dấu có nghĩa được giữ nguyên ("gia" trong "tham gia").
- Bổ sung từ điển vòng 2: ~500 cách nói mới cho 70 từ khóa, 37 từ khóa mới (file `cong_cu/tu_khoa_bo_sung.py`).

## Vòng 4 → 5

**Vấn đề**: "nam vien thi" (nằm viện thì) bị hiểu thêm là "viễn thị" (tật khúc xạ).
**Thử**: bỏ cụm sửa chính tả chồng lên cụm khác → làm hỏng 25 câu đúng ("mất thẻ" + "thẻ bảo hiểm y tế" dùng chung chữ "thẻ"), chỉ sửa được 6 câu → **giảm 0,8%**, bỏ cách này.
**Cách khác**: không sửa một chữ thành chữ khác nếu dạng không dấu của nó là hư từ rất hay gặp ("thi"→"thì", "la"→"là"…).

## Vòng 5 → 6
- **Vấn đề:** cả 68 câu "không tìm thấy" đều bị loại ngay ở bước kiểm tra lĩnh vực: câu không dấu một từ ("the bao hiem"), "Điề 23" viết sai.
- **Cách xử lý:** kiểm tra lĩnh vực thêm cách so không dấu và gần đúng (chỉ với chữ lạ, không có trong từ vựng). Đọc số Điều/Khoản bằng độ giống chuỗi ≥ 0,75. Bỏ các từ lĩnh vực dễ nhầm ("điều", "đóng", "khoản").
- **Kết quả:** 87,7%, câu ngoài lĩnh vực vẫn đúng 100%.

## Vòng 6 → 7
- **Vấn đề:** câu hỏi "bao lâu", "cần giấy tờ gì", "là gì" không chỉ về chủ đề mà chỉ về loại câu trả lời (Khoản về thời hạn, hồ sơ, định nghĩa).
- **Cách xử lý:** thêm 3 từ khóa "loại câu hỏi" nối tới các Khoản tương ứng. Gỡ các cách nói thời gian khỏi từ khóa "cấp thẻ" để khỏi nuốt mất chữ "bao lâu".
- **Kết quả:** 88,6%.

## Vòng 7 → 8
- **Vấn đề:** lỗi nhầm phụ âm sinh ra chữ có thật ("côn ty", "mứt", "hếc hạn", "da đình", "niên tục"), nên khớp không dấu và khớp gần đúng đều bỏ qua.
- **Cách xử lý:** thêm mức **khớp đồng âm**: mỗi chữ đổi sang mã phát âm (đầu: tr→ch, gi/r/v→d, x→s, n→l; cuối: ng/nh→n, c/ch→t). Hai cụm cùng mã thì coi là khớp. Thứ tự ưu tiên: đúng → không dấu → đồng âm → gần đúng.
- **Kết quả:** 90,0% (nhầm phụ âm 81,9 → 89,8%, sai dấu 86,4 → 89,8%).

## Vòng 8 → 9
- **Vấn đề:** thiếu cách nói đời thường ("không thuộc diện nào", "mua lẻ", "giao thẻ cho nhân viên", "khám bệnh từ xa", "có giá trị từ khi nào"…). "miễn phí không" kéo nhầm về mức hưởng.
- **Cách xử lý:** thêm các cách nói này vào từ điển, thêm từ khóa "giao thẻ" (Điều 39.3), gỡ "miễn phí không".
- **Kết quả:** 92,1%.

## Vòng 9 → 10
- **Vấn đề:** máy tự dò vị trí theo chữ nên một từ khóa bị gắn vào rất nhiều Khoản chỉ vì có nhắc chữ đó (ví dụ "thanh tra", "khiếu nại"). Khoản nhóm gán tay (đúng nhất) bị loãng điểm.
- **Cách xử lý:** Excel từ khóa có thêm cột `vi_tri_chinh` (Khoản gán tay). Khoản máy tự dò chỉ nhận HE_SO_PHU × điểm.
- **Khảo sát HE_SO_PHU (Top-1 / Top-3):** 1,0 → 67,7 / 92,1; 0,7 → 75,1 / 94,0; 0,5 → 77,9 / 94,6; 0,3 → 78,3 / 94,9; **0,2 → 78,9 / 95,0**; 0,1 → 78,2 / 94,9; 0,0 → 77,4 / 95,0. Chọn 0,2.

## Vòng 10 → 11
- **Vấn đề:** sau khi điểm của Khoản gán tay đã rõ ràng hơn, lan truyền 0,2 lại kéo các Khoản của từ khóa liên quan lên quá cao và làm sai Top-1. Khi tắt hẳn lan truyền, kết quả còn tốt hơn: 83,1 / 95,5.
- **Cách xử lý:** khảo sát lại HE_SO_LAN (Top-1 / Top-3): 0 → 83,1 / 95,5; **0,02 → 83,0 / 95,8**; 0,05 → 82,1 / 95,4; 0,1 → 82,1 / 95,1; 0,2 → 78,9 / 95,0; 0,5 → 64,6 / 90,7. Chọn 0,02: từ khóa liên quan chỉ đóng vai trò **phân xử** khi hai Khoản gần bằng điểm.
- **Bài học:** các hệ số ảnh hưởng lẫn nhau. Đổi một hệ số thì phải khảo sát lại các hệ số khác.
- **Kết quả theo loại (Top-3):** gốc 97,4; không dấu 96,2; sai dấu 95,1; nhầm phụ âm 95,8; gõ nhầm 92,1; Telex 97,4; viết tắt 97,3; không dấu + viết tắt 96,6; đồng nghĩa 92,1; đời thường 96,6; ngoài lĩnh vực 100.

## Vòng 11 → 12
- **Vấn đề:** công thức độ đặc trưng 1/(1+ln n) do nhóm tự đặt, không có nguồn để trích dẫn khi báo cáo.
- **Cách xử lý:** thay bằng **IDF chuẩn** của Spärck Jones (1972), chuẩn hóa về [0, 1]: ln(N/n)/ln N, với N = 242 Khoản. Khảo sát lại HE_SO_CHU (0,3 / 0,5 / 0,8). IDF chuẩn + 0,8 cho kết quả 83,1 / 95,8, bằng công thức cũ (83,0 / 95,8).
- **Bài học:** khi hai cách cho kết quả như nhau thì chọn cách có cơ sở lý thuyết rõ ràng.

## Vòng 12 → 13
- **Vấn đề (phát hiện khi chạy thử web):** "Đổi thẻ bảo hiểm y tế mất mấy ngày?" bị hiểu thành "rơi thẻ". Lý do: mã phát âm bỏ dấu trước nên "đ" thành "d", rồi lại gộp chung với "r". Thực tế "đ" là âm riêng, không ai nhầm "đổi" với "rơi".
- **Cách xử lý:** mã phát âm tính trên chữ có dấu và giữ riêng "đ". Thêm một lỗi khác cũng đã sửa: chữ "thẻ" bị nhận nhầm là "thế" (dấu hiệu câu hỏi tiếp theo) khi so không dấu. Giờ chỉ so không dấu khi người dùng gõ không dấu.
- **Kết quả:** 83,3 / 95,7, ngang vòng 12. Giữ bản sửa vì nó đúng về ngữ âm và sửa được lỗi thấy rõ khi demo.


---

## Kiểm tra trên tập test (chạy 1 lần sau khi chốt vòng 13)

**Cách làm:**
- Chia **70% dev / 30% test**.
- **Dev** = 2.403 câu trong `cau_hoi_danh_gia.xlsx`, dùng ở vòng 1–13 để sửa từ điển và chọn hệ số.
- **Test** = 1.019 câu **mới** trong `cau_hoi_test.xlsx`, tạo bằng `cong_cu/tao_tap_test.py`:
  - 111 câu gốc soạn mới, căn cứ ghi theo đúng Khoản trong luật;
  - 8 kiểu biến thể (không dấu, sai dấu, nhầm phụ âm, gõ nhầm, Telex, viết tắt…) sinh từ các câu gốc đó;
  - 61 câu đồng nghĩa, 40 câu đời thường, 30 câu ngoài lĩnh vực (có câu bẫy: "mũ bảo hiểm", "bảo hiểm thất nghiệp"…).
- Câu test nào giống câu dev từ 80% trở lên thì bỏ. Biến thể đi theo câu gốc nên không lọt sang dev.
- Chạy `python cong_cu/cham_diem.py test` **đúng 1 lần**. **Không** sửa từ điển hay hệ số dựa trên câu test sai.

| Bộ câu | Số câu | Hệ thống top-1 | Hệ thống top-3 | Ctrl+F top-1 | Ctrl+F top-3 |
|---|---|---|---|---|---|
| Dev (vòng 13) | 2.403 | 83,3% | 95,7% | 33,7% | 48,9% |
| **Test** | 1.019 | **56,9%** | **71,1%** | 40,6% | 55,6% |

**Nhận xét trung thực:**
- **Test thấp hơn dev khoảng 25 điểm.** Đây là hiện tượng *quá khớp* (overfitting): từ điển từ khóa và hệ số đã chỉnh theo đúng câu dev. Với câu mới, nhiều cách nói chưa có trong từ điển. Ví dụ, câu "Ai hướng dẫn thi hành Luật?" và "Tiền còn dư trong năm dùng vào đâu?" không khớp được từ khóa nào.
- **Hệ thống vẫn hơn Ctrl+F 15,5 điểm (top-3)**, nhất là khi người dùng gõ sai:
  - không dấu: 69% so với 14%;
  - không dấu + viết tắt: 72% so với 14%;
  - đời thường: 72,5% so với 30%;
  - ngoài lĩnh vực: 83% so với 0%.
- **Với câu gốc viết chuẩn, Ctrl+F nhỉnh hơn** (77,5% so với 73%). Câu test được soạn khi đang đọc luật nên dùng nhiều chữ giống văn bản luật, có lợi cho Ctrl+F. Còn câu dev lấy từ cách hỏi của người dùng.
- **Hướng cải tiến:**
  - mở rộng từ điển bằng câu hỏi thật của người khác, không phải người soạn dev;
  - khi không khớp từ khóa nào, dùng điểm trùng chữ mạnh hơn.
  - Muốn đo lại sau khi cải tiến thì phải dùng một tập test mới.

---

## Cải tiến lần 2 – sửa quá khớp đúng quy trình (16/12/2026)

### Nguyên tắc
- Câu test đã xem lỗi thì không còn là test. Vì vậy **tập test lần 1 được gộp vào dev**. Dev giờ có 3.422 câu: `cau_hoi_danh_gia.xlsx` cộng `cau_hoi_dev_2.xlsx`.
- Mọi phân tích và chỉnh sửa **chỉ làm trên dev**.
- Hệ số chọn bằng **kiểm định chéo 5 phần (5-fold)**:
  - chia dev thành 5 phần theo câu gốc;
  - mỗi lần chọn hệ số trên 4 phần, đo trên phần còn lại;
  - chọn hệ số **ổn định qua các lần**, không chọn đỉnh cao nhất.
- Soạn **tập test lần 2 mới hoàn toàn** (`cong_cu/cau_hoi_test.py`):
  - soạn trước khi xem kết quả hệ thống;
  - khoảng một nửa câu viết kiểu đời thường;
  - đã loại câu giống dev từ 80% trở lên;
  - **chạy đúng 1 lần**.

### Bước 1 – Phân nhóm lỗi trên dev (điểm nền 75,4% / 88,4%)

| Nhóm lỗi (câu sai top 3) | Tỷ lệ |
|---|---|
| Sai Điều: từ khóa dẫn sai chỗ hoặc thiếu từ khóa | 73% |
| Đúng Điều, sai Khoản | 16% |
| Bị coi nhầm là ngoài lĩnh vực | 10% |
| Câu ngoài lĩnh vực mà vẫn trả lời | 1% |

### Bước 2 – Các kỹ thuật đã bổ sung

| Vấn đề | Kỹ thuật | Nguyên tắc | Nguồn |
|---|---|---|---|
| Khoản đúng không được điểm nếu câu hỏi không khớp từ khóa nào trong từ điển | **Khớp chữ BM25** cho mọi Khoản (`tra_cuu/bm25.py`) | Chữ hiếm có giá trị cao, chữ lặp lại thì cộng ít dần, có bù trừ độ dài Khoản. Chữ đưa về mã phát âm (chịu được không dấu, nhầm phụ âm), xét cả cặp 2 âm tiết | Robertson & Walker 1994. k1 = 1,2 và b = 0,75 theo mặc định của tài liệu |
| Người dân nói khác với chữ trong luật ("công ty" và "người sử dụng lao động") | **Mở rộng câu hỏi bằng từ đồng nghĩa tổng quát** (`tra_cuu/tu_dong_nghia.py`, khoảng 110 cặp) | Soạn theo vốn từ hành chính chung, **không** theo câu sai. Cụm 1 âm tiết phải khớp đúng chữ có dấu | Query expansion. Hướng phát triển: PhoW2V |
| Đúng Điều nhưng sai Khoản, vì máy không biết câu đang hỏi "ai", "bao lâu", "bao nhiêu %"… | **Phân loại câu hỏi theo kiểu câu trả lời** (`tra_cuu/loai_cau_hoi.py`, 6 loại) | Luật NẾU–THÌ trên mẫu câu: hỏi "do ai quy định" thì ưu tiên Khoản có "Chính phủ / Bộ trưởng quy định" | Li & Roth 2002 |
| Câu gõ sai nặng ("BHYc", "the" không dấu) bị từ chối | **Nới kiểm tra lĩnh vực** | Câu khớp từ 2 từ khóa chủ đề trở lên, hoặc có chữ dạng "bhy…", thì coi là thuộc lĩnh vực | Quy tắc chung |
| Hệ số chọn trên toàn dev dễ "học thuộc" | **5-fold cross-validation** | Chọn trên 4 phần, đo trên phần chừa ra, lấy trung bình | Kỹ thuật chuẩn của học máy và đánh giá hệ thống |

### Bước 3 – Chọn hệ số bằng 5-fold

| Cấu hình (dev 3.422 câu) | Top-1 | Top-3 |
|---|---|---|
| Cách cũ (chữ trùng chỉ cho Khoản có từ khóa) | 75,4% | 88,4% |
| + BM25 (hệ số khớp 0,8) | 77,3% | 91,1% |
| + nới kiểm tra lĩnh vực | 77,5% | 91,4% |
| + phân loại câu hỏi (hệ số loại 0,2) | **78,0%** | **91,8%** |

- Hệ số khớp chữ: **cả 5/5 lần chọn 0,8**. Nếu đẩy lên 2,0 thì tụt còn 87%, vì hệ thống lúc đó gần như thành Ctrl+F.
- Hệ số loại câu hỏi: 4/5 lần chọn 0,2.
- Hệ số lan truyền: 0, 0,02 hay 0,05 chênh nhau dưới 0,5 điểm, nên giữ 0,02.
- **Ước lượng 5-fold (điểm với câu chưa gặp): 77,9% / 91,5%.**

### Bước 4 – Test lần 2 (1.606 câu mới, chạy 1 lần)

| Bộ câu | Số câu | Hệ thống top-1 | Hệ thống top-3 | Ctrl+F top-1 | Ctrl+F top-3 |
|---|---|---|---|---|---|
| Dev (sau cải tiến) | 3.422 | 78,0% | 91,8% | 35,8% | 50,9% |
| **Test lần 2** | **1.606** | **60,6%** | **76,2%** | 31,1% | 50,6% |
| *(Test lần 1, hệ thống cũ)* | *1.019* | *56,9%* | *71,1%* | *40,6%* | *55,6%* |

**Nhận xét trung thực:**
- **Hệ thống hơn Ctrl+F 25,6 điểm top 3 trên câu mới.** Lần 1 chỉ hơn 15,5 điểm.
  - Ctrl+F lần này được 50,6%, sát với mức 50,9% của nó trên dev. Như vậy tập test lần 2 không thiên vị Ctrl+F như lần 1.
- **Mức điểm trên câu mới tăng từ 71,1% lên 76,2%.** Lưu ý: hai tập test khác nhau, nên đây chỉ là so sánh tương đối.
- **Vẫn còn chênh khoảng 15 điểm giữa dev/5-fold (91,5%) và test (76,2%).**
  - Nguyên nhân: từ điển từ khóa ban đầu vẫn được soạn trong lúc nhìn câu dev.
  - 5-fold chỉ giúp chọn hệ số cho khách quan. Nó không sửa được độ phủ của từ điển với câu hỏi hoàn toàn mới.
- **Điểm yếu còn lại:**
  - câu đời thường dài, nhiều thông tin thừa: 63,8%;
  - câu gõ nhầm phím: 70,9%;
  - câu đồng nghĩa: 70,1%.
- **Hướng phát triển:**
  - thu thập câu hỏi thật của người dân để mở rộng từ điển;
  - dùng word embedding tiếng Việt (PhoW2V) để tìm từ gần nghĩa tự động.

---

## Cải tiến lần 3 – câu hỏi thật của người dân và 4 kỹ thuật mới (16/12/2026)

### Vướng mắc
Test lần 2 chỉ đạt 76,2%, thấp hơn nhiều so với 91,5% của 5-fold. Giả thuyết của nhóm: từ điển thiếu cách nói thực tế của người dân.

### Cách làm
1. **Thu thập 115 câu hỏi thật** từ các trang hỏi đáp công khai (cong_cu/cau_hoi_thuc_te.py).
   - Nguồn: mục Hỏi – Đáp BHYT của Cổng thông tin BHXH Việt Nam, giao lưu trực tuyến BHXH 2017, vietnamnet 2017, Tuổi Trẻ/PLO 2024.
   - Chỉ lấy nội dung câu hỏi, bỏ tên người, số điện thoại, địa chỉ.
   - Bỏ những câu luật không trả lời được, ví dụ lỗi ứng dụng hay hỏi tuyến của một bệnh viện cụ thể.
   - Căn cứ do nhóm gán theo luật hiện hành.
2. **Chia đôi ngẫu nhiên** (hạt giống cố định): nửa A (57 câu) dùng để học; nửa B (58 câu) **cất đi làm test 3**, không xem.
3. Rút cách nói từ nửa A đưa vào từ điển, ví dụ "gia hạn, mua tiếp" → tham gia liên tục, "đồng chi trả" → cùng chi trả, "thông tuyến" → khám trái tuyến. Từ điển tăng lên 151 từ khóa.
4. Thử thêm **4 kỹ thuật**, chọn bằng 5-fold trên dev (3.479 câu, đã gồm nửa A):

| Kỹ thuật | Nguyên lý | Nguồn | Kết quả 5-fold | Quyết định |
|---|---|---|---|---|
| Suy luận dựa trên tình huống (CBR) | Tìm câu hỏi mẫu giống nhất, lấy đáp án của nó bỏ phiếu | Aamodt & Plaza 1994; Burke và cộng sự 1997 (FAQ Finder) | Câu đời thường và câu thật tăng (66→70, 47→54), nhưng tổng top 1 giảm 77,4 → 75,3 | **Loại** |
| Tập trung ý chính của câu dài | Phần sau dấu phẩy hoặc "thì" là ý hỏi, phần trước chỉ là bối cảnh | Moldovan và cộng sự 2000 | Câu đời thường giảm 66 → 59 | **Loại** |
| Gộp xếp hạng (RRF) | Gộp thứ hạng từ 3 nguồn thay vì cộng điểm | Cormack và cộng sự 2009 | Top 1 tụt còn 52,1% | **Loại** |
| Mở rộng truy vấn tự động (PRF) | Lấy chữ đặc trưng của Khoản xếp đầu bổ sung vào câu hỏi | Rocchio 1971 | Top 1 giảm 77,4 → 75,1 ở mọi mức; 5-fold chọn "tắt" cả 5/5 lần | **Loại** |

5. **Thử trên test 2** với từ điển mới: **59,2% / 75,7%**, thấp hơn một chút so với 60,6% / 76,2%.

### Phân tích nguyên nhân (soi 95 câu sai của test 2)
Bước này làm test 2 không còn là bài kiểm tra trung thực, nên sau đó test 2 được gộp vào dev.

| Nhóm lỗi | Số câu | Ví dụ |
|---|---|---|
| Sai hẳn Điều | 40 | "Tiêm botox có được bảo hiểm trả không?" → Điều 21 (đúng: 23) |
| Sai Điều ở câu 1 nhưng đúng trong top 3 | 24 | – |
| Đúng Điều, sai Khoản | 20 | – |
| Không khớp từ khóa nào | 7 | "shipper", "phụ hồ", "người giúp việc" |
| Bị từ chối nhầm là ngoài lĩnh vực | 4 | – |

Phát hiện 2 nguyên nhân chính:
- **Lỗi khớp đồng âm (lỗi code):** câu gõ đúng dấu vẫn bị đổi sang chữ khác, ví dụ "viện thì" thành "viễn thị", "lạc mất" thành "lác mắt", "cho người bệnh" thành "chở người bệnh". Đã sửa: chữ có thật mà người dùng đã gõ dấu thì không được đổi sang chữ chỉ khác dấu thanh.
  - Bản sửa đầu chặt quá, làm nhóm nhầm phụ âm tụt 79,3 → 73,1, nên phải nới lại.
  - Bản cuối: dev 77,1 / 91,2, test 2 lên 76,0.
- **Cụm "cách hỏi" bị tính như nội dung:** "có được bảo hiểm trả không" kéo về Điều 21, trong khi nội dung (botox) thuộc Điều 23. Nhóm người ("người có công", "sinh viên") kéo về Điều 12, dù câu hỏi mức hưởng, mức đóng hay lương căn cứ. Xử lý ở cải tiến lần 4.

### Bài học
- Thêm dữ liệu (cách nói thật) **không tự động** làm điểm tăng: cách nói của người hỏi ở test 2 khác cách nói nhóm thu được.
- Kỹ thuật "nghe hay" (CBR, RRF, PRF) có thể làm điểm **giảm**. Chỉ giữ cái gì 5-fold xác nhận có ích.

---

## Cải tiến lần 4 – khung câu hỏi, ngoại lệ và test 3 (16/12/2026)

### Vướng mắc
Phân tích test 2 cho thấy cụm "cách hỏi" bị tính như nội dung.
- Ví dụ: "có được bảo hiểm trả không" kéo về Điều 21.
- Từ chỉ nhóm người kéo về Điều 12.

Ma trận nhầm lẫn trên **dev** cũng cho thấy cùng loại lỗi:

| Đúng | Hệ thống trả về | Số câu (dev) |
|---|---|---|
| Điều 12 | Điều 13 | 27 |
| Điều 22 (mức hưởng) | Điều 12 | 21 |
| Điều 26 | Điều 19 | 19 |
| Điều 13 / 14 / 15 | Điều 12 | 14 / 11 / 10 |
| Điều 23 | Điều 22 / 21 | 11 / 7 |

Điều 12 "hút" nhầm nhiều nhất: 92 câu. Như vậy lý do sửa có căn cứ từ dev, không chỉ từ test 2.

### Cách xử lý (đều là kỹ thuật dựa trên tri thức)

| Kỹ thuật | Nguyên lý | Nguồn |
|---|---|---|
| Khung câu hỏi (frame) | 6 khung: hỏi có được chi trả, mức hưởng, mức đóng, căn cứ đóng, phương thức đóng, giá trị thẻ. Mỗi khung có Điều ứng viên lấy theo **tên Điều** trong luật. Từ khóa nằm gọn trong phần khung bị giảm mức kích hoạt; Khoản thuộc Điều ứng viên được cộng điểm | Minsky 1975 |
| Ngoại lệ thắng quy định chung | Hỏi chuyện chi trả mà nội dung thuộc Điều 23 thì Khoản Điều 23 được ưu tiên | McDermott & Forgy 1978 (specificity); nguyên tắc luật riêng trước luật chung |
| Phân cấp khái niệm (is-a) | Bổ sung khái niệm con cho các nhóm của Điều 23 (botox, sửa mũi → thẩm mỹ…) theo hiểu biết y khoa chung | Quillian 1968 |

Không làm: liên kết ức chế (trùng vai trò với luật ngoại lệ) và hiệu ứng fan (cụm gây lỗi chỉ nối với vài Khoản, nên cơ chế này không giúp được).

**Lưu ý trung thực:** một vài khái niệm con (botox, sửa mũi, trai hay gái) có trong câu sai của test 2. Vì vậy test 2 được gộp vào dev và **không dùng để chấm nữa**.

### Quy trình
1. **Gộp test 2 vào dev** (cau_hoi_dev_3.xlsx): dev có **5.085 câu**. Mốc so sánh trên dev mới là 71,7% / 86,6%.
2. **5-fold trên dev, 36 cấu hình** (3 × 4 × 3):

| Cấu hình | Top-1 / Top-3 (5-fold) |
|---|---|
| Không khung, không ngoại lệ | 71,7 / 86,6 |
| Chỉ ngoại lệ 0,5 | 71,9 / 86,8 |
| Khung 1,0 | 73,1 / 87,2 |
| **Giảm từ trong khung 0,5 + khung 1,0 + ngoại lệ 0,5 (được chọn 4/5 lần)** | **73,3 / 87,4** |

   **Ước lượng 5-fold: 73,2% / 87,3%** (+1,5 top-1, +0,7 top-3).
3. **Soạn test 3 trước khi có kết quả 5-fold** (cong_cu/cau_hoi_test.py):
   - 119 câu gốc mới cùng biến thể;
   - 39 câu đời thường;
   - 21 câu ngoài lĩnh vực;
   - **73 câu hỏi thật**: 58 câu nửa B cất từ vòng 3, cộng 15 câu mới thu từ các trang hỏi đáp BHXH chưa dùng.
   - Câu giống dev từ 80% trở lên bị loại (93 câu).
   - Tổng 1.157 câu; dev : test = 81 : 19.

### Kết quả test 3 (chạy 1 lần)

| Loại câu | Số câu | Top-1 | Top-3 | Ctrl+F top-3 |
|---|---|---|---|---|
| Câu gốc | 119 | 63,9% | 79,0% | 71,4% |
| Không dấu | 119 | 63,0% | 79,0% | 15,1% |
| Gõ nhầm phím | 119 | 59,7% | 73,1% | 65,5% |
| Từ đồng nghĩa | 72 | 68,1% | 80,6% | 61,1% |
| Hỏi kiểu đời thường | 39 | 41,0% | 69,2% | 20,5% |
| **Câu hỏi thật của người dân** | 73 | **41,1%** | **65,8%** | 42,5% |
| Ngoài lĩnh vực (từ chối đúng) | 21 | 85,7% | 85,7% | 0,0% |
| **TẤT CẢ** | **1.157** | **61,6%** | **77,6%** | **50,8%** |

Dev (5.085 câu): 73,2% / 87,3%.

**Nhận xét:**
- Hệ thống hơn Ctrl+F **26,8 điểm** top-3.
- Riêng câu không dấu: 79,0% so với 15,1%.
- Câu hỏi thật là phần khó nhất: chỉ 41,1% đúng ở câu đầu và 65,8% trong top 3. Vẫn hơn Ctrl+F (21,9% và 42,5%).

### Phân tích câu sai của test 3 (sau khi chạy, không chỉnh theo)
Xét 231 câu gồm câu gốc, câu đời thường và câu thật: có 109 câu sai ở câu đầu.

| Nhóm | Số câu |
|---|---|
| Sai hẳn Điều | 50 |
| Đúng trong top 3 nhưng không đứng đầu | 28 |
| Đúng Điều, sai Khoản | 25 |
| Không khớp từ khóa | 4 |
| Bị từ chối nhầm | 2 |

Câu hỏi thật sai câu đầu 43/73 câu.

| Nguyên nhân | Ví dụ |
|---|---|
| Từ "thủ tục" bị hiểu là thủ tục khám bệnh (Điều 28) | "Thẻ ghi sai giới tính, đổi ở đâu, thủ tục thế nào?" → Điều 28 (đúng: Điều 19) |
| Từ chỉ nhóm người vẫn kéo về Điều 12/13 | "Người tự mua BHYT đóng dựa vào mức tiền nào?" → 13.4 (đúng: 14.4) |
| Nhầm 22.3 (đổi nơi tạm trú) với 22.4 (tự đi trái tuyến) | "Có thẻ ở Hà Nội, chuyển vào sống ở Đà Nẵng…" → 22.4 |
| Luật ngoại lệ kích hoạt nhầm | "Công ty đóng chậm nên thẻ tạm dừng, có được hưởng không?" → Điều 23 (đúng: 49.4) |
| Câu thật nhiều ý, cần 2 Khoản | "Bố mẹ hết hạn thẻ hộ gia đình, đang chờ thẻ thân nhân công an, có đóng tự nguyện 3 tháng được không?" |
| Thiếu cách nói | "bán vé số dạo", "mở shop online" |

### Phương án thử nghiệm tiếp theo (chưa làm, đánh giá bằng dev + 5-fold và một test 4 mới)

| Vấn đề | Phương án |
|---|---|
| "thủ tục" mơ hồ | Khung "thủ tục [X]": hỏi thủ tục của việc gì thì về Điều của việc đó (17 cấp thẻ, 18 cấp lại, 19 đổi thẻ, 26 đổi nơi khám) |
| Nhóm người kéo lệch | Gán **vai trò** trong khung: nhóm người là chủ thể, không phải nội dung hỏi (ngữ pháp cách, Fillmore 1968) |
| Câu nhiều ý | Tách câu thành các ý, trả lời mỗi ý một Khoản |
| Thiếu cách nói | Dùng vector từ tiếng Việt (PhoBERT, Nguyen & Nguyen 2020) để gợi ý từ gần nghĩa cho người soạn từ điển |

---

## Cải tiến lần 5 – web trả lời thẳng câu hỏi (sau test 3, 16/12/2026)

Các thay đổi dưới đây làm **sau khi đã chạy test 3**. Số 61,6% / 77,6% của test 3 giữ nguyên, không tính lại.
Muốn đo các thay đổi này cho trung thực thì phải soạn bộ test 4 mới.

### Vướng mắc (từ góp ý khi dùng thử web)
- Trang kết quả rối: kết quả, cây suy diễn, ghi chú lẫn vào nhau. Người dùng đọc xong vẫn không biết câu trả lời.
- Chỉ trích Khoản luật, không trả lời thẳng câu hỏi.
- Trả lời không khớp câu hỏi. Ví dụ:
  - "lợi ích của đóng BHYT" bị trả về Điều 44.
  - "lương 8 triệu đóng bao nhiêu" bị tính thành "BHYT trả 80% chi phí".
  - "mất thẻ, làm lại ở đâu" không nói nơi làm.
- Chỉ hỏi được 1 câu một lần.
- "Luật ghi" chỉ trích câu đầu của Khoản.
- Từ điển thiếu cách nói: nhiều Điều chỉ có 1–2 từ khóa, Điều 9 và 52 chưa có từ khóa nào.

### Cách xử lý
| Vướng mắc | Cách xử lý |
|---|---|
| Trang rối | Chia 2 tab: **Câu trả lời** và **Quy trình xử lý** (Bước 1 chuẩn hóa → … → Bước 7 so với Ctrl+F); bỏ cây suy diễn lùi, thay bằng dòng "Cách tính: Vì … → …" |
| Không trả lời thẳng | Thêm phần **Kết luận** (`tra_cuu/ket_luan.py`). Thứ tự ưu tiên câu trả lời: kết quả suy diễn NẾU–THÌ → khung "có được chi trả không" (Điều 23 → Không, Điều 21/22 → Có) → câu "có phải tham gia không" → câu trả lời mẫu cùng căn cứ → câu trả lời lời thường soạn cho từng Khoản (245 Khoản, `du_lieu/tra_loi_khoan.xlsx`) |
| Kết luận phải đúng tri thức | Chỉ kết luận từ Khoản mà **từ khóa** trỏ tới, không kết luận từ Khoản chỉ trùng chữ; không có từ khóa nào thì báo "chưa chắc" |
| Hỏi "ở đâu / bao lâu / giấy tờ gì" | Nhận ra loại hỏi chi tiết. Tìm trong các Khoản liên quan Khoản có ý đó (cơ quan, số ngày, đơn đề nghị…) và đưa lên đầu câu trả lời |
| Hỏi "miễn phí / có phải đóng không" | Dùng luật NẾU–THÌ suy ra **nhóm tham gia** từ đối tượng rồi mới trả lời (nghèo → ngân sách đóng; cận nghèo, sinh viên → hỗ trợ một phần…). Bản đầu đoán theo chữ "miễn phí" nên trả lời sai cận nghèo là "Có", đã sửa |
| Hỏi tiền đóng có số tiền | Câu có "đóng / trừ lương" thì mục tiêu suy diễn là **mức đóng**, không phải "BHYT trả". Câu có "lương" thì suy ra người đi làm và tính tiền đóng (4,5% theo Nghị định 146/2018/NĐ-CP; Luật ghi tối đa 6%) |
| Hỏi nhiều câu | Tách ở dấu "?", ";", xuống dòng; trả lời lần lượt; câu sau mượn ngữ cảnh câu trước chỉ khi bản thân câu có từ khóa BHYT |
| Trích luật cụt | Trích nguyên văn cả Khoản (đủ điểm a, b, c), gồm mọi Khoản đã dùng để trả lời |
| Thiếu cách nói | Rà 57 Điều, thêm cách nói đời thường cho 37 từ khóa và 3 từ khóa mới (Điều 9, 38, 52); chỉ thêm cụm ≥ 2 chữ |

### Kết quả trên tập dev (5.085 câu, để kiểm tra không làm tụt)

| Loại câu | Trước (top 1 / top 3) | Sau (top 1 / top 3) |
|---|---|---|
| Câu gốc | 76,2 / 89,9 | 76,4 / 89,9 |
| Không dấu | 73,5 / 87,9 | 73,7 / 88,1 |
| Gõ thiếu/thừa/nhầm phím | 66,3 / 82,5 | 66,7 / 82,5 |
| Hỏi kiểu đời thường | 61,4 / 79,3 | **62,8 / 80,0** |
| Câu hỏi thật của người dân | 49,1 / 71,9 | 49,1 / 71,9 |
| **Tất cả (5.085 câu)** | **73,2 / 87,4** | **73,4 / 87,4** |

Nhận xét:
- Không loại câu nào bị tụt. Hệ số lan truyền tốt nhất vẫn là 0,02.
- Số chỉ tăng nhẹ, vì bộ chấm chỉ đo **tìm đúng Khoản**, không đo phần Kết luận. Phần lớn cải tiến lần này nằm ở cách trả lời.
- Từ khóa mới chủ yếu cho các Điều ít câu dev (9, 38, 46, 52…).
- Muốn đo chất lượng câu trả lời thì cần chấm tay phần Kết luận trên câu hỏi thật, và cần bộ test 4 mới.

### Chấm tay phần Kết luận (bộ chấm tự động không đo được phần này)
Thang chấm:
- **Đúng ý:** trả lời đúng điều người hỏi theo Luật.
- **Một phần:** có thông tin liên quan nhưng chưa trả lời thẳng.
- **Sai:** sai hoặc gây hiểu lầm.

So 2 cách trả lời:
- **Bản cũ:** câu trả lời nhanh lấy từ câu mẫu, không có thì là nguyên văn Khoản xếp đầu.
- **Bản mới:** phần Kết luận.

| Bộ câu hỏi thật | Bản cũ (Đúng / Một phần / Sai) | Bản mới (Đúng / Một phần / Sai) |
|---|---|---|
| 73 câu thật của test 3 | 7 / 27 / 39 | 10 / 30 / 33 |
| **38 câu thật mới của test 4** (chưa dùng để chỉnh) | 2 / 17 / 19 | **4 / 15 / 19** |

Nhận xét trung thực:
- Phần Kết luận giúp được ít.
- Khoảng một nửa số câu sai ở **cả hai bản** là do **tìm sai Khoản ngay từ đầu**. Khi đó phần trả lời không cứu được.
- Câu hỏi thật thường kể dài, hỏi về thủ tục cụ thể, hoặc hỏi điều Luật không ghi (ứng dụng, mã thẻ, hoàn tiền).
- Chấm tay cũng lộ ra lỗi do chính phần mới gây ra, đã sửa **sau khi chấm**. Bảng trên là bản trước khi sửa:
  - cụm "nhà nước đóng" trong lời kể bị hiểu là câu hỏi "có miễn phí không";
  - "Thời hạn" bắt nhầm cụm "6 tháng lương cơ sở";
  - "nơi giải quyết" lấy nhầm "công ty" cho câu hỏi của sinh viên;
  - "đến đâu" (mức độ) bị hiểu là hỏi địa điểm.
- Bảng chấm chi tiết: `du_lieu/cham_tay_ket_luan_test3.xlsx`, `du_lieu/cham_tay_ket_luan_test4.xlsx`.

### Test 4 (510 câu mới, chạy 1 lần)
Cách làm:
- Gộp test 3 vào dev (`du_lieu/cau_hoi_dev_4.xlsx`).
- Viết câu gốc và câu đời thường mới, sinh biến thể gõ sai với hạt giống ngẫu nhiên 1616.
- Thu **38 câu hỏi thật mới** từ 14 trang hỏi đáp BHXH chưa dùng.
- Bộ lọc độ giống đã **loại 69/170 câu** do nhóm viết vì giống câu dev từ 80% trở lên. Điều này cho thấy câu do người chỉnh hệ thống tự viết dễ trùng cách nói cũ. Vì vậy test 4 nhỏ hơn test 3.

| Loại câu | Số câu | Hệ thống top 1 / top 3 | Ctrl+F top 3 |
|---|---|---|---|
| Câu gốc + 8 kiểu gõ sai | 425 | 64–69 / 84–88 | 10–71 |
| Hỏi kiểu đời thường | 35 | 57,1 / 68,6 | 37,1 |
| **Câu hỏi thật của người dân** | 38 | **42,1 / 65,8** | 50,0 |
| Ngoài lĩnh vực | 12 | 75,0 | 0,0 |
| **Tất cả** | **510** | **64,5 / 82,9** | **50,6** |

So với test 3 (61,6 / 77,6):
- Top 3 cao hơn 5,3 điểm. Nhưng **không so thẳng được**, vì 2 bộ câu khác nhau về số lượng và độ khó.
- Câu hỏi thật vẫn ở mức cũ (test 3: 41,1 / 65,8). Đây vẫn là điểm yếu chính.
- Hệ thống hơn Ctrl+F **32,3 điểm** top 3.

### Dev sau khi gộp test 3 (6.242 câu, chạy lại 16/12)
- Tất cả: **71,2% top-1 / 85,6% top-3** (Ctrl+F 33,6 / 50,8). Thấp hơn dev cũ (73,4 / 87,4) vì test 3 có nhiều câu khó và 73 câu hỏi thật.
- Câu hỏi thật trong dev (130 câu): 44,6 / 68,5. Hỏi kiểu đời thường: 58,2 / 77,7.
- Hệ số lan truyền: 0 → 71,0 / 85,6; **0,02 → 71,2 / 85,6**; 0,05 → 71,0 / 85,4; 0,1 → 70,8 / 85,2. Vẫn giữ 0,02.

### Thêm: hiện Khoản được dẫn chiếu
- Khoản luật hay viết "đối tượng quy định tại khoản 6 và khoản 7 Điều 12". Người đọc phải tự đi tra.
- Giờ web tự nhận ra chỗ dẫn chiếu (`tra_cuu/dan_chieu.py`) và hiện nút xem nhanh Khoản được nhắc tới, kèm lời giải thích dễ hiểu.
- Có 52 Khoản có dẫn chiếu.

---

## Cải tiến lần 6 – added by Phúc 'Marshal' Đường

- Thêm `pyproject.toml` nhằm tuân thủ theo PEP518 và bổ sung 1 số thư viện mới
- Đưa ra kiến trúc mới nhằm cải thiện các khuyết điểm hiện tại. Chi tiết ở README.md
- Build embedding và test. Ý tưởng: thay vì search bằng regex đơn thuần dễ sai sẽ lấy cả văn bản luật, chunking và embedding, sau đó lưu thành knowledge base (KB); khi tìm dẫn chứng sẽ tìm bằng vector sẽ chính xác hơn là chỉ xài regex. Chi tiết các xử lý này nằm trong thư mục embedding, bao gồm: code xử lý, notebook test, và lưu embeddings hiện tại
- Tích hợp LLM (chi tiết cách setup để sử dụng xin đọc README.md). Ý tưởng: sau khi user input câu hỏi, đẩy vào model embedding rồi search trong knowledge base, sau đó quăng đoạn văn bản có liên quan đến câu hỏi vào LLM để nó dựa vào đó trả lời. **Lưu ý quan trọng:** do load cả model embedding nên lần đầu tiên chạy streamlit sẽ có thể rất lâu do phải down model từ HF về

---

## Tóm tắt cho PPT: quá trình cải tiến (vướng mắc → cách xử lý → kết quả)

| # | Vướng mắc | Cách xử lý (kỹ thuật) | Kết quả |
|---|---|---|---|
| 1 | Người dùng gõ không dấu, viết tắt, Telex, nhầm phụ âm | Chuẩn hóa câu: bung viết tắt, sửa Telex, so không dấu, so theo mã phát âm | Dev top 3 đạt 90,0% (vòng 8) |
| 2 | Từ khóa tự dò gắn vào quá nhiều Khoản | Khoản gán tay được đủ điểm, Khoản tự dò chỉ được 20% | 95,0% (vòng 10) |
| 3 | Lan truyền quá mạnh kéo kết quả sai chỗ | Khảo sát và giảm mức lan còn 0,02 | 95,8% (vòng 11) |
| 4 | Công thức tự chế, không có nguồn | Đổi sang IDF chuẩn (Spärck Jones 1972) | 95,8% (vòng 12) |
| 5 | **Thử câu mới chỉ còn 71,1%: quá khớp** | Nhận ra từ điển đã được chỉnh theo câu dev. Gộp test cũ vào dev, đặt quy tắc không chỉnh theo test | Thiết lập lại quy trình đánh giá trung thực |
| 6 | Khoản đúng không được điểm khi từ điển không có cách nói | **BM25** (Robertson 1994) và **từ đồng nghĩa tổng quát** | Dev 88,4% → 91,1% |
| 7 | Đúng Điều nhưng sai Khoản | **Phân loại câu hỏi theo kiểu câu trả lời** (Li & Roth 2002) | Top 1: 77,3% → 78,0% |
| 8 | Hệ số chọn dễ "học thuộc" | **5-fold cross-validation** | Ước lượng 77,9% / 91,5%, hệ số ổn định 5/5 lần |
| 9 | Cần con số trung thực | Soạn **test lần 2 mới (1.606 câu)**, chạy 1 lần | **60,6% / 76,2%**, hơn Ctrl+F **+25,6 điểm** |
| 10 | Chưa có câu hỏi thật của người dân | Thu 115 câu thật, chia nửa A học / nửa B kiểm tra; thử CBR, ý chính, RRF, PRF | Từ điển thêm không giúp (75,7%); 4 kỹ thuật đều bị 5-fold loại |
| 11 | Lỗi khớp đồng âm ("lạc mất" → "lác mắt") | Không đổi chữ có thật đã gõ dấu sang chữ chỉ khác dấu thanh | Sửa lỗi; bản đầu quá chặt phải nới lại |
| 12 | Cách hỏi bị tính như nội dung | **Khung câu hỏi** (Minsky 1975) + **ngoại lệ thắng quy định chung** | 5-fold 73,2% / 87,3% (+1,5 top-1) |
| 13 | Con số chính thức | **Test 3 mới (1.157 câu, có 73 câu thật)**, chạy 1 lần | **61,6% / 77,6%**, hơn Ctrl+F **+26,8 điểm** |
| 14 | Web trả lời không đúng ý người hỏi | Phần **Kết luận** (ưu tiên suy diễn NẾU–THÌ, hỏi ở đâu / bao lâu / giấy tờ gì, miễn phí theo nhóm đối tượng), 2 tab, trích đủ Khoản, hiện Khoản dẫn chiếu | Chấm tay 38 câu thật mới: Đúng ý 2 → 4, Sai giữ 19 |
| 15 | Đo lại sau cải tiến | **Test 4 mới (510 câu, có 38 câu thật)**, chạy 1 lần | **64,5% / 82,9%**, hơn Ctrl+F **+32,3 điểm**; câu thật 42,1 / 65,8 |

**Bài học:**
- Điểm cao trên bộ câu dùng để chỉnh không chứng minh hệ thống tốt.
- Phải tách dev/test và chọn hệ số bằng kiểm định chéo.
- Phải báo cả con số thấp.

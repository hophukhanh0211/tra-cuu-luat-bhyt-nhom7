# Hệ thống tra cứu Luật Bảo hiểm y tế – Nhóm 7

Đồ án cuối kỳ môn Trí tuệ nhân tạo, lớp CS106.G11.CN2.TTNT, Trường ĐH Công nghệ Thông tin – ĐHQG TP.HCM.
Giảng viên: PGS.TS. Nguyễn Đình Hiển.

Hệ cơ sở tri thức tra cứu Luật BHYT (văn bản hợp nhất 40/VBHN-VPQH ngày 16/3/2026). Hệ thống dùng
**mạng ngữ nghĩa + lan truyền kích hoạt** để hiểu câu hỏi gõ tự do, và **luật NẾU–THÌ** để tính mức đóng, mức hưởng.

Kiến trúc hiện tại của hệ thống như sau:

```mermaid
graph TD
    User([Người dùng nhập câu hỏi]) --> SearchModule[Bộ lọc & Tìm kiếm]
    
    subgraph "Giai đoạn 1: Tìm kiếm & Trích xuất (Retrieval & Extraction)"
        SearchModule --> VectorSearch[<b>Embedding Search</b><br/>Tìm theo ý nghĩa câu]
        SearchModule --> KeywordSearch[<b>Mạng ngữ nghĩa + BM25</b><br/>Tìm theo từ khóa/số Điều]
        SearchModule --> FactExtract[<b>LLM Extraction</b><br/>Rút trích: Đối tượng, Tuyến khám...]
    end

    VectorSearch & KeywordSearch --> TopClauses[Danh sách Khoản luật liên quan]
    FactExtract --> RuleEngine[<b>Expert Logic</b><br/>Hệ luật NẾU-THÌ]

    subgraph "Giai đoạn 2: Xử lý tri thức (Reasoning)"
        RuleEngine --> RuleResult[Kết quả tính toán: %, Số tiền, Điều kiện]
    end

    subgraph "Giai đoạn 3: Tổng hợp (Synthesis)"
        TopClauses --> LLMPrompt[Prompt Template]
        RuleResult --> LLMPrompt
        User --> LLMPrompt
        LLMPrompt --> LLM[<b>LLM</b><br/>Chỉ viết lại câu trả lời]
    end

    LLM --> FinalAns[Câu trả lời: Tự nhiên + Chính xác + Có căn cứ]
    FinalAns --> UI[Hiển thị UI Streamlit]
```

| Thư mục | Nội dung |
|---|---|
| [`ChuongTrinh/`](ChuongTrinh/) | Mã nguồn, cơ sở tri thức (Excel), công cụ chấm điểm, ảnh demo. Xem [README](ChuongTrinh/README.md) |
| [`BaoCao/`](BaoCao/) | Slide thuyết trình, bản nháp báo cáo Word, technical report |
| [`VIEC_CON_LAI.md`](VIEC_CON_LAI.md) | Việc đã xong và việc còn lại cho người làm tiếp |

## Chạy thử

Đầu tiên là phải copy file `sample.env` ra thành `.env` và vào sửa lại:
```bash
LLM_TOKEN: token của LLM, đang xài Gemini nhé
LLM_MODEL: tên model
EMBEDDING_MODEL: model dùng để encode. Để mặc định hoặc nếu đổi thì nhớ build lại knowledge base
```

File `.env` sẽ **không** được commit theo lên git và mọi người nên làm vậy :D không là tốn tiền ráng chịu :D

Sau đó thì mới cài library và chạy (lưu ý là đang follow PEP518 nên cài môi trường là cài cái file `pyproject.toml`)

```bash
pip install -e .
streamlit run ChuongTrinh/app.py
```

## Kết quả chính

Trên tập test 4 (510 câu mới, chạy 1 lần): **64,5% top-1, 82,9% top-3**, hơn tìm kiếm Ctrl+F 32,3 điểm top-3.
Riêng 38 câu hỏi thật của người dân: 42,1% top-1, 65,8% top-3. Chi tiết và giới hạn của cách đánh giá ở
[`ChuongTrinh/NHAT_KY_CAI_TIEN.md`](ChuongTrinh/NHAT_KY_CAI_TIEN.md).

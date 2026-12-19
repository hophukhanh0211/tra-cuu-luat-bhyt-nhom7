# các hàm xử lý sử dụng LLM và knowledge base mới
import numpy as np
import google.generativeai as genai
from sklearn.metrics.pairwise import cosine_similarity

def search_kb(query_text, model, knowledge_base):
    # trả về 3 kq gần nhất
    query_vec = model.encode([query_text])
    scores = cosine_similarity(query_vec, knowledge_base['embeddings'])[0]
    top_indices = np.argsort(scores)[-3:][::-1]
    return top_indices

def get_kb_article(id, knowledge_base):
    return knowledge_base['articles'].get(id, {})

def prepare_context(query_text, model, knowledge_base):
    context_string = ""
    added_articles = set()
    top_chunks = search_kb(query_text, model, knowledge_base)
    for chunk in top_chunks:
        article = knowledge_base['chunks'][chunk]['article_id']
        article_info = get_kb_article(article, knowledge_base)
        header = f"--- CĂN CỨ: {article_info.get('title', 'Không rõ Điều')} ---\n"
        specific_clause = f"Nội dung cụ thể: {knowledge_base['chunks'][chunk]['content']}\n"
        parent_context = ""
        if article not in added_articles:
            full_text_article = article_info.get('content', [])
            full_text_article += '\n'
            parent_context = f"Toàn văn Điều này để tham khảo: {full_text_article}\n"
            added_articles.add(article)
        context_string += header + specific_clause + parent_context + "\n"
    return context_string

def generate_answer(query, model, knowledge_base, llm):
    context = prepare_context(query, model, knowledge_base)

    prompt = f"""
    BẠN LÀ TRỢ LÝ PHÁP LÝ CHUYÊN NGHIỆP VỀ BẢO HIỂM Y TẾ VIỆT NAM.
    Nhiệm vụ của bạn là giải đáp thắc mắc dựa trên các quy định sau đây.

    [DỮ LIỆU PHÁP LÝ]
    {context}

    [RÀNG BUỘC]
    1. Chỉ sử dụng thông tin trong [DỮ LIỆU PHÁP LÝ]. Không tự bịa quy định.
    2. Nếu thông tin không có, hãy nói: "Tôi không tìm thấy quy định cụ thể cho trường hợp này."
    3. Nếu có các câu hỏi liên quan đến mức đóng bảo hiểm, trong trường hợp quy định chỉ ra rằng được chi trả bằng ngân sách Nhà nước thì phải dẫn ra quy định và đưa ra con số (toàn bộ hoặc một phần); tương tự cho trường hợp nếu là người tham gia chi trả.
    4. Văn phong: Lịch sự, rõ ràng, trích dẫn đúng số Điều/Khoản.
    5. Ưu tiên sử dụng con số từ [KẾT QUẢ TÍNH TOÁN LOGIC] để trả lời.

    CÂU HỎI: {query}
    TRẢ LỜI:
    """

    # 2. Gọi Gemini API
    response = llm.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.1, # Thấp để tránh sáng tạo (ảo giác)
            # max_output_tokens=1000
        )
    )

    return response.text

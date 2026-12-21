# thực chất script này xào lại từ notebook test_embedding.ipynb :D
import os
import re
import numpy as np
from docx import Document
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import pickle

load_dotenv()
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL')

DOCX_PATH = r"..\du_lieu\goc\Luat_BHYT_VBHN_40-2026_modified.docx"
OUTPUT_PATH = r"data\embeddings_data.pkl"

current_chuong = None
current_chuong_text = ''
chuong_title_flag = False
current_dieu = None
current_dieu_text = ''
par_id = 1
re_chuong = re.compile(r'^Chương ([A-Z]+)')
re_chuong_title = re.compile(r'^[A-Z]+$')
re_dieu = re.compile(r'^Điều (\d+[a-z]?)\.\s+(.*)')

model = SentenceTransformer(EMBEDDING_MODEL)

doc = Document(DOCX_PATH)

knowledge_base = {
    "chapters": {},
    "articles": {},
    "chunks": [],
    "embeddings": [],
}

for para in doc.paragraphs:
    text = para.text.strip()

    match_chuong = re_chuong.match(text)
    match_dieu = re_dieu.match(text)
    # xác định chương
    if (match_chuong):
        # lưu toàn văn chương hiện tại lại (nếu đã có, ko thì thôi :D vì sẽ có trường hợp chạy đầu tiên)
        if (current_chuong_text != ''):
            knowledge_base['chapters'][current_chuong]['content'] = current_chuong_text
            current_chuong_text = ''
        current_chuong = match_chuong.group(1)
        current_chuong_text += text
        current_chuong_text += '\n'
        knowledge_base['chapters'][current_chuong] = {}
        chuong_title_flag = True
        continue
    # ko phải số chương thì nằm trong 3 trường hợp:
    else:
        # tên chương, cái này chỉ có 1 dòng
        if (chuong_title_flag):
            current_chuong_text += text
            current_chuong_text += '\n'
            knowledge_base['chapters'][current_chuong]['title'] = text
            chuong_title_flag = False
            continue
        # gặp điều/khoản
        elif (match_dieu):
            # y như phía trên, lưu toàn văn nếu đã có
            if (current_dieu_text != ''):
                knowledge_base['articles'][current_dieu]['content'] = current_dieu_text
                current_dieu_text = ''
            current_dieu = match_dieu.group(1)
            current_dieu_text += text
            current_dieu_text += '\n'
            current_chuong_text += text
            current_chuong_text += '\n'
            knowledge_base['articles'][current_dieu] = {}
            knowledge_base['articles'][current_dieu]['chapter_id'] = current_chuong
            knowledge_base['articles'][current_dieu]['title'] = match_dieu.group(2)
            # cái này để đánh id cho paragraph phía sau:
            par_id = 1
            continue
        # trong trường hợp gặp text thì ghi vô chunks
        else:
            current_dieu_text += text
            current_dieu_text += '\n'
            current_chuong_text += text
            current_chuong_text += '\n'
            _ = {
                "id": f'{current_dieu}.{par_id}',
                "article_id": current_dieu,
                "content": text,
                "search_text": f'Chương {current_chuong} | Điều {current_dieu} | (Đoạn #{current_dieu}.{par_id}) | {text}'
            }
            knowledge_base['chunks'].append(_)
            par_id += 1

_embedding = [chunk['search_text'] for chunk in knowledge_base['chunks']]
_embedding = model.encode(_embedding, show_progress_bar=True)

knowledge_base['embeddings'] = _embedding

with open(OUTPUT_PATH, 'wb') as _f:
    pickle.dump(knowledge_base, _f)
"""Dẫn chiếu: tìm các Khoản mà một Khoản nhắc tới ("khoản 6 và khoản 7 Điều 12", "khoản 1 Điều này",
"điểm a khoản 2 Điều 12", "các khoản 1, 2 và 3 Điều 12") để hiển thị kèm, người đọc khỏi phải tự tra.
Chỉ dẫn chiếu tới Khoản trong Luật này; dẫn chiếu sang luật khác (Luật Bảo hiểm xã hội…) thì bỏ qua."""
import re

_MAU = re.compile(r'khoản\s+(\d+[a-z]?(?:(?:\s*,\s*|\s+và\s+|\s+hoặc\s+)(?:khoản\s+)?\d+[a-z]?)*)\s+(?:của\s+)?Điều\s+(\d+[a-z]?|này)'
                  r'(?!\s+(?:của\s+)?(?:Luật|Bộ luật|Nghị định)\s+(?!này))', re.IGNORECASE)


def dan_chieu(ma: str, kho) -> list[str]:
    """-> mã các Khoản được Khoản `ma` nhắc tới (theo thứ tự xuất hiện, không trùng, bỏ chính nó)."""
    k = kho.van_ban[ma]
    ra = []
    for m in _MAU.finditer(k['noi_dung']):
        dieu = k['dieu'] if m.group(2).lower() == 'này' else m.group(2)
        for so in re.findall(r'\d+[a-z]?', m.group(1)):
            ma2 = f'{dieu}.{so}'
            if ma2 in kho.van_ban and ma2 != ma and ma2 not in ra:
                ra.append(ma2)
    return ra

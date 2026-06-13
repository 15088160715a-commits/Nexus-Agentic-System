# --- START OF FILE file_parser.py ---

import io
from pypdf import PdfReader
import docx


def extract_text_from_file(uploaded_file):
    """提取上传文件中的纯文本内容"""
    if uploaded_file is None:
        return ""

    filename = uploaded_file.name
    text = ""

    try:
        if filename.endswith(".pdf"):
            pdf_reader = PdfReader(uploaded_file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"

        elif filename.endswith(".docx"):
            doc = docx.Document(uploaded_file)
            for para in doc.paragraphs:
                text += para.text + "\n"

        elif filename.endswith(".txt"):
            text = uploaded_file.getvalue().decode("utf-8")

        else:
            return "⚠️ 不支持的文件格式，目前支持 PDF, DOCX, TXT。"

        # 为了防止极其庞大的合同把大模型的脑容量撑爆（Token超出限制），截取前 8000 个字符
        if len(text) > 8000:
            text = text[:8000] + "\n\n...（后文因长度限制已截断）..."

        return text.strip()
    except Exception as e:
        return f"文件解析失败: {str(e)}"
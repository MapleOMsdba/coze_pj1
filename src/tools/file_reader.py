"""
作业批改工具 - 文件读取模块
支持读取 docx, pdf 文件，以及 zip 压缩包
"""

import os
import zipfile
from typing import List, Dict, Any, Optional
from docx import Document


def read_docx_content(file_path: str) -> Optional[str]:
    """
    读取 docx 文件内容，支持文本、表格和图片

    Args:
        file_path: docx 文件路径

    Returns:
        文件的文本内容
    """
    if not os.path.exists(file_path):
        return None

    try:
        doc = Document(file_path)
        content_parts = []

        # 读取段落
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                content_parts.append(text)

        # 读取表格
        for table in doc.tables:
            for row in table.rows:
                row_texts = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        row_texts.append(cell_text)
                if row_texts:
                    content_parts.append(" | ".join(row_texts))

        return "\n".join(content_parts)

    except Exception as e:
        print(f"读取 docx 文件失败: {e}")
        return None


def read_pdf_content(file_path: str) -> Optional[str]:
    """
    读取 pdf 文件内容

    Args:
        file_path: pdf 文件路径

    Returns:
        文件的文本内容
    """
    if not os.path.exists(file_path):
        return None

    try:
        import fitz  # PyMuPDF
        doc = fitz.open(file_path)
        content_parts = []

        for page in doc:
            text: str = page.get_text()
            if text and isinstance(text, str) and text.strip():
                content_parts.append(text.strip())

        doc.close()
        return "\n\n".join(content_parts)

    except ImportError:
        # 如果没有 PyMuPDF，尝试使用 pdfplumber
        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                content_parts = []
                for page in pdf.pages:
                    text = page.extract_text()
                    if text and isinstance(text, str) and text.strip():
                        content_parts.append(text)
                return "\n\n".join(content_parts)
        except Exception:
            return None
    except Exception as e:
        print(f"读取 pdf 文件失败: {e}")
        return None


def read_zip_contents(file_path: str) -> List[Dict[str, Any]]:
    """
    读取 zip 压缩包中的所有作业文件

    Args:
        file_path: zip 文件路径

    Returns:
        包含所有作业内容的列表
    """
    if not os.path.exists(file_path) or not file_path.endswith('.zip'):
        return []

    results = []

    try:
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            for file_info in zip_ref.infolist():
                if file_info.is_dir():
                    continue

                filename = file_info.filename.lower()

                # 只处理 docx 和 pdf 文件
                if filename.endswith('.docx') or filename.endswith('.pdf'):
                    # 解压到临时目录
                    extract_dir = os.path.join('/tmp', 'homework_extract', os.path.basename(file_path).replace('.zip', ''))
                    os.makedirs(extract_dir, exist_ok=True)

                    zip_ref.extract(file_info, extract_dir)
                    extracted_path = os.path.join(extract_dir, file_info.filename)

                    # 读取文件内容
                    if extracted_path.endswith('.docx'):
                        content = read_docx_content(extracted_path)
                    elif extracted_path.endswith('.pdf'):
                        content = read_pdf_content(extracted_path)
                    else:
                        continue

                    if content:
                        # 从文件名提取学生信息
                        basename = os.path.basename(file_info.filename)
                        student_name = _extract_name_from_filename(basename)
                        student_id = _extract_id_from_filename(basename)

                        results.append({
                            "file_path": extracted_path,
                            "original_filename": file_info.filename,
                            "student_name": student_name,
                            "student_id": student_id,
                            "content": content,
                        })

    except Exception as e:
        print(f"读取 zip 文件失败: {e}")

    return results


def _extract_name_from_filename(filename: str) -> str:
    """从文件名中提取学生姓名"""
    import re

    # 移除扩展名
    name_part = os.path.splitext(filename)[0]

    # 尝试匹配各种格式
    patterns = [
        r'[\d_]+(.+?)_作业',  # 2307011121_张远帅_作业03
        r'[\d_]+(.+?)_',      # 2307011121_张远帅_
        r'(.+?)_作业',         # 张远帅_作业
        r'(.+?)-\d+',          # 张远帅-03
    ]

    for pattern in patterns:
        match = re.search(pattern, name_part)
        if match:
            return match.group(1)

    return name_part


def _extract_id_from_filename(filename: str) -> str:
    """从文件名中提取学号"""
    import re

    # 匹配学号格式（通常是9-10位数字）
    match = re.search(r'(\d{9,10})', filename)
    if match:
        return match.group(1)

    return ""


def read_file_content(file_path: str) -> str:
    """统一读取文件内容，自动识别文件类型
    
    Args:
        file_path: 文件路径
        
    Returns:
        文件内容（文本）
    """
    import os
    
    if not os.path.exists(file_path):
        return f"[文件不存在: {file_path}]"
    
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.docx':
        content = read_docx_content(file_path)
        return content if content else f"[无法读取 DOCX 文件: {file_path}]"
    elif ext == '.pdf':
        content = read_pdf_content(file_path)
        return content if content else f"[无法读取 PDF 文件: {file_path}]"
    elif ext == '.zip':
        contents = read_zip_contents(file_path)
        result = []
        for item in contents:
            result.append(f"=== {item['filename']} ===")
            if item['content']:
                result.append(item['content'])
            if item.get('images'):
                result.append(f"[包含 {len(item['images'])} 张图片]")
            result.append("")
        return "\n".join(result)
    elif ext in ['.txt', '.md', '.py', '.json', '.xml', '.html']:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"[读取失败: {str(e)}]"
    else:
        return f"[不支持的文件类型: {ext}]"

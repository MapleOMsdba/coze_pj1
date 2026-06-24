import json
import os
import io
import zipfile
import tempfile
from typing import Any, Dict, List

# ZIP 解压安全限制
MAX_ZIP_EXTRACT_SIZE = 100 * 1024 * 1024  # 100MB

from PIL import Image
import pytesseract
from docx import Document
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import pdfplumber
import fitz

from langchain.tools import tool
from langchain_core.messages import HumanMessage
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context


def _ocr_image(img_data: bytes) -> str:
    """OCR 识别图片文字"""
    try:
        img = Image.open(io.BytesIO(img_data))
        text = pytesseract.image_to_string(img, lang='chi_sim+eng')
        return text.strip() if text.strip() else ""
    except Exception:
        return ""


def _read_pdf_content(file_path: str) -> str:
    """读取 PDF 内容"""
    content_parts = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    content_parts.append(text)
                tables = page.extract_tables()
                for table in tables:
                    if table:
                        table_str = "\n".join([" | ".join([str(cell) if cell else "" for cell in row]) for row in table])
                        content_parts.append(f"\n[表格]\n{table_str}\n[/表格]\n")
    except Exception as e:
        return f"PDF读取失败: {str(e)}"
    return "\n\n".join(content_parts)


def _read_docx_content(file_path: str) -> tuple:
    """读取 DOCX 内容，返回 (文本, OCR结果)"""
    content_parts = []
    ocr_results = []
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                content_parts.append(text)
        for table in doc.tables:
            table_rows = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                if any(row_data):
                    table_rows.append(" | ".join(row_data))
            if table_rows:
                content_parts.append("\n[表格]\n" + "\n".join(table_rows) + "\n[/表格]")
        
        # OCR 识别图片
        for idx, rel in enumerate(doc.part.rels.values()):
            if "image" in rel.reltype:
                img_text = _ocr_image(rel.target_part.blob)
                if img_text:
                    ocr_results.append(f"【图片{idx+1}OCR】\n{img_text}")
    except Exception as e:
        return f"DOCX读取失败: {str(e)}", []
    
    main_text = "\n\n".join(content_parts)
    ocr_text = "\n\n".join(ocr_results) if ocr_results else ""
    return main_text, ocr_text


def _extract_and_process_docx_from_zip(zf: zipfile.ZipFile, name: str) -> tuple:
    """从 ZIP 中提取并处理 DOCX，返回 (文本, OCR结果)"""
    # 使用临时文件避免并发覆盖
    with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp:
        temp_path = tmp.name
        tmp.write(zf.read(name))
    try:
        return _read_docx_content(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def _read_zip_content(file_path: str) -> Dict[str, Any]:
    """读取 ZIP 文件，先解压再处理每个文件"""
    all_contents = []
    total_extracted_size = 0
    try:
        with zipfile.ZipFile(file_path, 'r') as zf:
            for name in zf.namelist():
                # 安全检查：跳过绝对路径和 ".." 路径
                if name.startswith('/') or '..' in name:
                    continue
                ext = name.rsplit('.', 1)[-1].lower()
                if ext in ('pdf', 'docx'):
                    # 检查文件大小
                    info = zf.getinfo(name)
                    total_extracted_size += info.file_size
                    if total_extracted_size > MAX_ZIP_EXTRACT_SIZE:
                        return {"error": f"ZIP 解压总大小超过限制 ({MAX_ZIP_EXTRACT_SIZE // (1024*1024)}MB)"}
                    if ext == 'pdf':
                        # 使用临时文件避免并发覆盖
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                            temp_path = tmp.name
                            tmp.write(zf.read(name))
                        try:
                            content = _read_pdf_content(temp_path)
                            all_contents.append(f"【文件: {name}】\n{content}")
                        finally:
                            if os.path.exists(temp_path):
                                os.remove(temp_path)
                    elif ext == 'docx':
                        text, ocr_text = _extract_and_process_docx_from_zip(zf, name)
                        full_content = text
                        if ocr_text:
                            full_content += "\n\n" + ocr_text
                        all_contents.append(f"【文件: {name}】\n{full_content}")
                elif ext in ('png', 'jpg', 'jpeg'):
                    # 图片直接 OCR
                    img_data = zf.read(name)
                    ocr_text = _ocr_image(img_data)
                    if ocr_text:
                        all_contents.append(f"【图片: {name}】\n{ocr_text}")
    except zipfile.BadZipFile:
        return {"error": "无效的 ZIP 文件"}
    except Exception as e:
        return {"error": f"ZIP处理失败: {str(e)}"}
    
    return {"success": True, "contents": all_contents}


def _resolve_path(file_path: str) -> str:
    """解析文件路径"""
    if os.path.isabs(file_path) or file_path.startswith('/'):
        return file_path
    assets_path = os.path.join(os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"), file_path)
    if os.path.exists(assets_path):
        return assets_path
    return file_path


def _read_file_content(file_path: str) -> Dict[str, Any]:
    """读取文件内容"""
    file_path = _resolve_path(file_path)
    if not os.path.exists(file_path):
        return {"success": False, "error": f"文件不存在"}
    
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.pdf':
        content = _read_pdf_content(file_path)
        return {"success": True, "content": content, "type": "pdf"}
    elif ext == '.docx':
        content, ocr_text = _read_docx_content(file_path)
        full_content = content + ("\n\n" + ocr_text if ocr_text else "")
        return {"success": True, "content": full_content, "type": "docx"}
    elif ext == '.zip':
        return _read_zip_content(file_path)
    else:
        return {"success": False, "error": f"不支持的文件类型"}


def _grade_single_homework(student_name: str, student_answer: str, answer_key: str, 
                          grading_rubric: str, total_score: float) -> Dict[str, Any]:
    """对单份作业进行评分"""
    from coze_coding_dev_sdk import LLMClient
    client = LLMClient()
    
    prompt = f"""你是作业批改教师。请根据标准答案和评分标准批改作业。

## 学生姓名：{student_name}
## 学生答案：{student_answer}
## 标准答案：{answer_key}
## 评分标准：{grading_rubric}
## 总分：{total_score}分

请严格按以下JSON格式输出：
{{
    "student_name": "{student_name}",
    "total_score": 得分数字,
    "total_max_score": {total_score},
    "grade": "优秀/良好/中等/及格/不及格",
    "questions": [
        {{
            "question_num": "题号",
            "max_score": 满分,
            "score": 得分,
            "correct": true或false,
            "error_analysis": "错误分析",
            "suggestion": "改进建议"
        }}
    ],
    "overall_feedback": "整体反馈"
}}"""
    
    try:
        response = client.invoke([HumanMessage(content=prompt)])
        result_text = str(response.content)
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0]
        return json.loads(result_text.strip())
    except Exception as e:
        return {"student_name": student_name, "total_score": 0, "error": str(e), "grade": "错误"}


def _create_grade_report_docx(results: List[Dict], output_path: str) -> str:
    """生成批改报告 DOCX"""
    import datetime
    doc = Document()
    doc.add_heading('作业批改报告', 0)
    doc.add_paragraph(f"批改时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
    doc.add_paragraph(f"作业份数：{len(results)}份")
    
    for result in results:
        doc.add_heading(f"学生：{result.get('student_name', '未知')}", level=1)
        p = doc.add_paragraph()
        p.add_run("总分：").bold = True
        p.add_run(f"{result.get('total_score', 0)}/{result.get('total_max_score', 100)} ({result.get('grade', '未知')})")
        
        if result.get('questions'):
            doc.add_heading('逐题批改', level=2)
            for q in result['questions']:
                doc.add_paragraph(f"第{q.get('question_num', '?')}题：{q.get('score', 0)}/{q.get('max_score', 0)}", style='List Bullet')
                if q.get('error_analysis'):
                    doc.add_paragraph(f"分析：{q.get('error_analysis')}", style='List Bullet')
        
        if result.get('overall_feedback'):
            doc.add_heading('整体反馈', level=2)
            doc.add_paragraph(result['overall_feedback'])
        doc.add_page_break()
    
    doc.save(output_path)
    return output_path


def _create_grade_table_excel(results: List[Dict], output_path: str) -> str:
    """生成成绩表 Excel"""
    wb = Workbook()
    ws = wb.active
    ws.title = "成绩表"
    headers = ["学号", "姓名", "总分", "满分", "得分率", "等级"]
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border
    
    for row_idx, result in enumerate(results, 2):
        total = result.get('total_score', 0)
        max_score = result.get('total_max_score', 100)
        rate = (total / max_score * 100) if max_score > 0 else 0
        row_data = [f"{row_idx-1:04d}", result.get('student_name', '未知'), total, max_score, f"{rate:.1f}%", result.get('grade', '未知')]
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin_border
    
    for col in 'ABCDEF':
        ws.column_dimensions[col].width = 12
    wb.save(output_path)
    return output_path


def _upload_to_storage(file_path: str) -> str:
    """上传文件到对象存储"""
    if not os.path.exists(file_path):
        return "文件不存在"
    try:
        from coze_coding_dev_sdk.s3 import S3SyncStorage
        storage = S3SyncStorage(
            endpoint_url=os.getenv("COZE_BUCKET_ENDPOINT_URL"),
            access_key="",
            secret_key="",
            bucket_name=os.getenv("COZE_BUCKET_NAME"),
            region="cn-beijing",
        )
        filename = os.path.basename(file_path)
        content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document" if file_path.endswith('.docx') else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        with open(file_path, "rb") as f:
            key = storage.upload_file(file_content=f.read(), file_name=filename, content_type=content_type)
        return storage.generate_presigned_url(key=key, expire_time=86400)
    except Exception as e:
        return f"上传失败: {str(e)}"


@tool
def grade_homework_tool(student_files: str, answer_file: str, rubric_file: str, total_score: float = 100.0) -> str:
    """批改学生作业的工具
    
    Args:
        student_files: 学生作业文件路径，多个用逗号分隔，支持 .pdf, .docx, .zip
        answer_file: 标准答案文件路径
        rubric_file: 评分标准文件路径
        total_score: 作业总分，默认100分
    
    Returns:
        JSON格式的批改结果和下载链接
    """
    ctx = request_context.get() or new_context(method="grade_homework")
    files = [f.strip() for f in student_files.split(',')]
    
    answer_result = _read_file_content(answer_file)
    if not answer_result.get('success'):
        return json.dumps({"success": False, "error": "读取答案失败"}, ensure_ascii=False)
    answer_key = answer_result.get('content', '')
    
    rubric_result = _read_file_content(rubric_file)
    if not rubric_result.get('success'):
        return json.dumps({"success": False, "error": "读取评分标准失败"}, ensure_ascii=False)
    grading_rubric = rubric_result.get('content', '')
    
    all_results = []
    for file_path in files:
        file_result = _read_file_content(file_path)
        if not file_result.get('success'):
            continue
        
        # 从文件名提取学生姓名
        basename = os.path.basename(file_path)
        if file_result.get('type') == 'zip':
            student_name = basename.replace('.zip', '')
        else:
            parts = basename.split('_')
            student_name = parts[1] if len(parts) > 1 else basename
        
        # 获取内容
        if file_result.get('type') == 'zip':
            contents = file_result.get('contents', [])
            if isinstance(contents, list):
                full_content = "\n\n".join(contents)
            else:
                full_content = str(contents)
        else:
            full_content = file_result.get('content', '')
        
        result = _grade_single_homework(
            student_name=student_name,
            student_answer=full_content,
            answer_key=answer_key,
            grading_rubric=grading_rubric,
            total_score=total_score
        )
        all_results.append(result)
    
    import datetime
    # 使用临时目录避免并发冲突
    output_dir = tempfile.mkdtemp(prefix='homework_grades_')
    timestamp_str = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    
    docx_path = os.path.join(output_dir, f"批改报告_{timestamp_str}.docx")
    _create_grade_report_docx(all_results, docx_path)
    
    excel_path = os.path.join(output_dir, f"成绩表_{timestamp_str}.xlsx")
    _create_grade_table_excel(all_results, excel_path)
    
    docx_url = _upload_to_storage(docx_path)
    excel_url = _upload_to_storage(excel_path)
    
    return json.dumps({
        "success": True,
        "total_students": len(all_results),
        "results": all_results,
        "download_urls": {"docx": docx_url, "excel": excel_url}
    }, ensure_ascii=False, indent=2)

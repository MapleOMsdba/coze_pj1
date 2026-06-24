"""
作业批改工具 - 输出模块
生成批改报告 docx 和成绩表 excel
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter


def generate_docx_report(
    results: List[Dict[str, Any]],
    output_dir: str
) -> str:
    """
    生成批改报告 docx 文件

    Args:
        results: 批改结果列表
        output_dir: 输出目录

    Returns:
        docx 文件路径
    """

    doc = Document()

    # 设置中文字体
    def set_run_font(run, font_name='微软雅黑', size=11, bold=False, color=None):
        run.font.name = font_name
        run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
        run.font.size = Pt(size)
        run.font.bold = bold
        if color:
            run.font.color.rgb = RGBColor(*color)

    # 标题
    title = doc.add_heading('作业批改报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 基本信息
    doc.add_paragraph(f"批改时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    doc.add_paragraph(f"批改人数：{len(results)} 人")
    doc.add_paragraph()

    # 逐个学生报告
    for idx, result in enumerate(results, 1):
        _add_student_report(doc, result, idx, set_run_font)

        if idx < len(results):
            doc.add_page_break()

    # 保存文件
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, '批改报告.docx')
    doc.save(filename)
    return filename


def _add_student_report(doc, result: Dict[str, Any], idx: int, set_run_font):
    """添加单个学生的报告"""

    # 学生信息标题
    heading = doc.add_heading(
        f'{idx}. {result.get("student_name", "未知学生")} - 批改详情',
        level=1
    )

    # 基本信息
    p = doc.add_paragraph()
    p.add_run("学号：").bold = True
    p.add_run(result.get("student_id", "-"))

    p = doc.add_paragraph()
    p.add_run("总分：").bold = True
    p.add_run(f"{result.get('total_score', 0)} 分  ")
    p.add_run("等级：").bold = True
    p.add_run(result.get("grade", "-"))

    # 逐题批改
    if result.get("question_scores"):
        doc.add_heading("逐题批改", level=2)

        for q_name, q_result in result["question_scores"].items():
            _add_question_review(doc, q_name, q_result, set_run_font)

    # 整体评价
    if result.get("overall_feedback"):
        doc.add_heading("整体评价", level=2)
        doc.add_paragraph(result["overall_feedback"])

    # 常见错误
    if result.get("common_mistakes"):
        doc.add_heading("常见错误", level=2)
        for mistake in result["common_mistakes"]:
            doc.add_paragraph(f"• {mistake}", style='List Bullet')

    # 改进建议
    if result.get("improvement_suggestions"):
        doc.add_heading("改进建议", level=2)
        for suggestion in result["improvement_suggestions"]:
            doc.add_paragraph(f"• {suggestion}", style='List Bullet')

    doc.add_paragraph()


def _add_question_review(doc, q_name: str, q_result: Dict, set_run_font):
    """添加单题批改详情"""

    p = doc.add_paragraph()
    p.add_run(f"【{q_name}】").bold = True
    p.add_run(f"  得分：{q_result.get('score', 0)}/{q_result.get('max_score', 10)}")

    # 正确部分
    if q_result.get("correct_parts"):
        p = doc.add_paragraph("✓ 正确部分：", style='List Bullet')
        for part in q_result["correct_parts"]:
            doc.add_paragraph(f"  • {part}", style='List Bullet')

    # 错误部分
    if q_result.get("wrong_parts"):
        p = doc.add_paragraph("✗ 错误部分：", style='List Bullet')
        for part in q_result["wrong_parts"]:
            doc.add_paragraph(f"  • {part}", style='List Bullet')

    # 反馈
    if q_result.get("feedback"):
        doc.add_paragraph(f"评价：{q_result['feedback']}")

    # 建议
    if q_result.get("suggestions"):
        doc.add_paragraph("建议：")
        for s in q_result["suggestions"]:
            doc.add_paragraph(f"  • {s}", style='List Bullet')

    doc.add_paragraph()


def generate_excel_scorecard(
    results: List[Dict[str, Any]],
    output_dir: str
) -> str:
    """
    生成成绩表 excel 文件

    Args:
        results: 批改结果列表
        output_dir: 输出目录

    Returns:
        excel 文件路径
    """

    wb = Workbook()
    ws = wb.active
    ws.title = "成绩表"

    # 样式定义
    header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell_alignment = Alignment(horizontal='center', vertical='center')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # 收集所有题目
    all_questions = set()
    for result in results:
        if result.get("question_scores"):
            all_questions.update(result["question_scores"].keys())
    questions = sorted(all_questions, key=lambda x: _extract_question_number(x))

    # 写入标题行
    headers = ["学号", "姓名", "总分", "等级"] + list(questions) + ["整体评价", "改进建议"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = border

    # 设置行高
    ws.row_dimensions[1].height = 30

    # 写入数据行
    for row_idx, result in enumerate(results, 2):
        student_id = result.get("student_id", "-")
        student_name = result.get("student_name", "未知学生")
        total_score = result.get("total_score", 0)
        grade = result.get("grade", "-")
        q_scores = result.get("question_scores", {})
        overall_feedback = result.get("overall_feedback", "")
        improvement = "; ".join(result.get("improvement_suggestions", []))

        # 基本信息
        ws.cell(row=row_idx, column=1, value=student_id).alignment = cell_alignment
        ws.cell(row=row_idx, column=2, value=student_name).alignment = cell_alignment
        ws.cell(row=row_idx, column=3, value=total_score).alignment = cell_alignment

        # 等级（带颜色）
        grade_cell = ws.cell(row=row_idx, column=4, value=grade)
        grade_cell.alignment = cell_alignment
        _set_grade_color(grade_cell, grade)

        # 逐题得分
        for col_idx, q_name in enumerate(questions, 5):
            q_result = q_scores.get(q_name, {})
            score = q_result.get("score", "-")
            ws.cell(row=row_idx, column=col_idx, value=score).alignment = cell_alignment

        # 整体评价和建议
        ws.cell(row=row_idx, column=len(headers)-1, value=overall_feedback)
        ws.cell(row=row_idx, column=len(headers), value=improvement)

        # 设置边框
        for col in range(1, len(headers) + 1):
            ws.cell(row=row_idx, column=col).border = border

    # 自动调整列宽
    for col in range(1, len(headers) + 1):
        max_length = 0
        column = get_column_letter(col)
        for row in range(1, len(results) + 2):
            cell = ws.cell(row=row, column=col)
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column].width = adjusted_width

    # 保存文件
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, '成绩表.xlsx')
    wb.save(filename)
    return filename


def _set_grade_color(cell, grade: str):
    """设置等级单元格颜色"""
    color_map = {
        'A': 'C6EFCE',  # 绿色
        'B': 'FFEB9C',  # 黄色
        'C': 'FFC7CE',  # 橙色
        'D': 'FFC7CE',  # 红色
    }
    fill_color = color_map.get(grade, 'FFFFFF')
    cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type='solid')


def _extract_question_number(q_name: str) -> int:
    """从题目名称中提取数字"""
    import re
    match = re.search(r'\d+', q_name)
    return int(match.group()) if match else 0

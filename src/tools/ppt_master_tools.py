"""
PPT Master 工具模块 - 封装 ppt-master 核心功能
"""
from tools.pdf_to_md_tool import pdf_to_markdown
from tools.doc_to_md_tool import doc_to_markdown
from tools.web_to_md_tool import web_to_markdown
from tools.project_init_tool import init_project
from tools.project_validate_tool import validate_project
from tools.svg_to_pptx_tool import export_pptx, finalize_svg
from tools.md_split_tool import split_markdown
from tools.upload_pptx_tool import upload_pptx
from tools.write_svg_tool import write_svg_page, batch_write_svg_pages
from tools.homework_grader_tool import grade_homework_tool

__all__ = [
    "pdf_to_markdown",
    "doc_to_markdown",
    "web_to_markdown",
    "init_project",
    "validate_project",
    "export_pptx",
    "finalize_svg",
    "split_markdown",
    "upload_pptx",
    "write_svg_page",
    "batch_write_svg_pages",
    "grade_homework_tool",
]

"""
PDF 转 Markdown 工具
"""
import subprocess
import os
import uuid
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# ppt-master 根目录，可通过环境变量 PPT_MASTER_HOME 覆盖
PPT_MASTER_HOME = os.getenv("PPT_MASTER_HOME", "/workspace/projects/ppt-master")


@tool
def pdf_to_markdown(source: str) -> str:
    """
    将 PDF 文件转换为 Markdown 格式。

    Args:
        source: PDF 文件的路径或 URL

    Returns:
        转换后的 Markdown 文本内容
    """
    ctx = request_context.get() or new_context(method="pdf_to_markdown")

    # 如果是 URL，先下载
    if source.startswith("http"):
        import urllib.request
        tmp_path = f"/tmp/{uuid.uuid4()}.pdf"
        urllib.request.urlretrieve(source, tmp_path)
        source = tmp_path

    # 执行转换脚本
    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/source_to_md/pdf_to_md.py"
    result = subprocess.run(
        ["python3", script_path, source],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"转换失败: {result.stderr}"

    # 读取生成的 md 文件
    md_path = source.replace(".pdf", ".md")
    if os.path.exists(md_path):
        with open(md_path, "r", encoding="utf-8") as f:
            return f.read()

    return result.stdout if result.stdout else "转换完成"

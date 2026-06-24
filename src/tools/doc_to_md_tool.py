"""
文档转 Markdown 工具 (支持 DOCX, HTML, EPUB)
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
def doc_to_markdown(source: str) -> str:
    """
    将文档文件 (DOCX, HTML, EPUB) 转换为 Markdown 格式。

    Args:
        source: 文档文件的路径或 URL

    Returns:
        转换后的 Markdown 文本内容
    """
    ctx = request_context.get() or new_context(method="doc_to_markdown")

    # 如果是 URL，先下载
    if source.startswith("http"):
        import urllib.request
        ext = source.split(".")[-1].split("?")[0]
        tmp_path = f"/tmp/{uuid.uuid4()}.{ext}"
        urllib.request.urlretrieve(source, tmp_path)
        source = tmp_path

    # 执行转换脚本
    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/source_to_md/doc_to_md.py"
    result = subprocess.run(
        ["python3", script_path, source],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"转换失败: {result.stderr}"

    # 读取生成的 md 文件
    base = os.path.splitext(source)[0]
    md_path = base + ".md"
    if os.path.exists(md_path):
        with open(md_path, "r", encoding="utf-8") as f:
            return f.read()

    return result.stdout if result.stdout else "转换完成"

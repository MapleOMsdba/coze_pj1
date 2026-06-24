"""
网页转 Markdown 工具
"""
import subprocess
import os
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# ppt-master 根目录，可通过环境变量 PPT_MASTER_HOME 覆盖
PPT_MASTER_HOME = os.getenv("PPT_MASTER_HOME", "/workspace/projects/ppt-master")


@tool
def web_to_markdown(url: str) -> str:
    """
    将网页 URL 转换为 Markdown 格式。

    Args:
        url: 网页 URL

    Returns:
        转换后的 Markdown 文本内容
    """
    ctx = request_context.get() or new_context(method="web_to_markdown")

    # 执行转换脚本
    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/source_to_md/web_to_md.py"
    result = subprocess.run(
        ["python3", script_path, url],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"转换失败: {result.stderr}"

    return result.stdout if result.stdout else "转换完成"

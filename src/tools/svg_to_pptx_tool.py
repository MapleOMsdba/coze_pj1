"""
SVG 到 PPTX 导出工具
"""
import subprocess
import os
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# ppt-master 根目录，可通过环境变量 PPT_MASTER_HOME 覆盖
PPT_MASTER_HOME = os.getenv("PPT_MASTER_HOME", "/workspace/projects/ppt-master")


@tool
def export_pptx(project_path: str) -> str:
    """
    将项目中的 SVG 文件导出为 PPTX 格式。

    Args:
        project_path: 项目目录路径

    Returns:
        导出的 PPTX 文件路径
    """
    ctx = request_context.get() or new_context(method="export_pptx")

    # 1. 分割 Markdown
    split_script = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/total_md_split.py"
    subprocess.run(
        ["python3", split_script, project_path],
        capture_output=True,
        cwd=PPT_MASTER_HOME
    )

    # 2. SVG 后处理
    finalize_script = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/finalize_svg.py"
    subprocess.run(
        ["python3", finalize_script, project_path],
        capture_output=True,
        cwd=PPT_MASTER_HOME
    )

    # 3. 导出 PPTX - 使用 --only native 只生成可编辑版本
    export_script = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/svg_to_pptx.py"
    result = subprocess.run(
        ["python3", export_script, project_path, "-s", "final", "--only", "native"],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"导出失败: {result.stderr}"

    # 查找生成的 PPTX 文件
    exports_dir = os.path.join(project_path, "exports")
    if os.path.exists(exports_dir):
        files = sorted(os.listdir(exports_dir))
        if files:
            pptx_path = os.path.join(exports_dir, files[-1])
            return f"PPTX 导出成功！\n路径: {pptx_path}"

    return f"导出完成，但未找到输出文件。\n{result.stdout}"





@tool
def finalize_svg(project_path: str) -> str:
    """
    对 SVG 文件进行后处理（嵌入图片、图标、修复等）。

    Args:
        project_path: 项目目录路径

    Returns:
        处理结果
    """
    ctx = request_context.get() or new_context(method="finalize_svg")

    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/finalize_svg.py"
    result = subprocess.run(
        ["python3", script_path, project_path],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"SVG 后处理失败: {result.stderr}"

    return f"SVG 后处理完成\n{result.stdout}"



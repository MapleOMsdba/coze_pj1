"""
Markdown 分割工具（用于演讲稿分割）

⚠️ 注意：此工具应在 SVG 页面生成之后使用！
它需要 svg_output/ 目录中有 SVG 文件才能正确匹配演讲稿。
标准流程顺序：
1. init_project - 初始化项目
2. [SVG 生成阶段 - 由 Agent 自动完成]
3. split_markdown - 分割演讲稿
4. finalize_svg - SVG 后处理
5. export_pptx - 导出 PPTX
"""
import subprocess
import os
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# ppt-master 根目录，可通过环境变量 PPT_MASTER_HOME 覆盖
PPT_MASTER_HOME = os.getenv("PPT_MASTER_HOME", "/workspace/projects/ppt-master")


@tool
def split_markdown(project_path: str) -> str:
    """
    将项目中的演讲稿（notes/total.md）分割为每页对应的文件。

    ⚠️ 前置条件：svg_output/ 目录中必须已有 SVG 文件！

    Args:
        project_path: 项目目录路径

    Returns:
        分割结果
    """
    ctx = request_context.get() or new_context(method="split_markdown")

    # 检查 SVG 文件是否存在
    svg_dir = os.path.join(project_path, "svg_output")
    if not os.path.exists(svg_dir):
        svg_files = []
    else:
        svg_files = [f for f in os.listdir(svg_dir) if f.endswith(".svg")]

    if not svg_files:
        # SVG 文件不存在，跳过分割（可能在生成中或不需要演讲稿）
        return f"跳过演讲稿分割：svg_output/ 目录为空或不存在。共找到 0 个 SVG 页面。"

    # 执行分割脚本
    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/total_md_split.py"
    result = subprocess.run(
        ["python3", script_path, project_path],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"演讲稿分割失败: {result.stderr}"

    return f"演讲稿分割完成\n共处理 {len(svg_files)} 个页面\n{result.stdout}"

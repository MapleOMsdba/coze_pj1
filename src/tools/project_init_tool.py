"""
项目初始化工具
"""
import subprocess
import os
import re
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# ppt-master 根目录，可通过环境变量 PPT_MASTER_HOME 覆盖
PPT_MASTER_HOME = os.getenv("PPT_MASTER_HOME", "/workspace/projects/ppt-master")


@tool
def init_project(name: str, content: str, format: str = "ppt169") -> str:
    """
    初始化一个新的 PPT 项目。

    Args:
        name: 项目名称（建议使用英文）
        content: PPT 内容大纲或详细内容的 Markdown 文本
        format: 画布格式，支持: ppt169 (16:9), ppt43 (4:3), red (小红书), story (短视频)

    Returns:
        项目路径和初始化结果
    """
    ctx = request_context.get() or new_context(method="init_project")

    # 验证格式
    valid_formats = ["ppt169", "ppt43", "red", "story"]
    if format not in valid_formats:
        return f"不支持的格式: {format}。支持的格式: {', '.join(valid_formats)}"

    # 执行初始化
    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/project_manager.py"
    result = subprocess.run(
        ["python3", script_path, "init", name, "--format", format],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    if result.returncode != 0:
        return f"项目初始化失败: {result.stderr}"

    # 提取项目路径
    output = result.stdout
    project_match = re.search(r"Created: (.+)", output)
    if project_match:
        project_path = project_match.group(1).strip()
    else:
        # 从 projects 目录查找
        project_path = f"/workspace/projects/ppt-master/projects/{name}_{format}_*"

    # 写入内容到 sources 目录
    # 找到实际的项目目录
    import glob
    if "*" in project_path:
        matches = glob.glob(project_path)
        if matches:
            project_path = matches[0]

    sources_dir = os.path.join(project_path, "sources")
    if os.path.exists(sources_dir):
        # 清理旧内容
        for f in os.listdir(sources_dir):
            os.remove(os.path.join(sources_dir, f))

        # 生成文件名（使用项目名）
        md_file = os.path.join(sources_dir, f"{name}.md")
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(content)

        return f"项目初始化成功！\n路径: {project_path}\n\n内容已保存到: {md_file}"

    return f"项目初始化成功！\n{output}"


@tool
def validate_project(project_path: str) -> str:
    """
    验证项目结构和配置。

    Args:
        project_path: 项目目录路径

    Returns:
        验证结果
    """
    ctx = request_context.get() or new_context(method="validate_project")

    script_path = f"{PPT_MASTER_HOME}/skills/ppt-master/scripts/project_manager.py"
    result = subprocess.run(
        ["python3", script_path, "validate", project_path],
        capture_output=True,
        text=True,
        cwd=PPT_MASTER_HOME
    )

    return result.stdout if result.returncode == 0 else f"验证失败: {result.stderr}"

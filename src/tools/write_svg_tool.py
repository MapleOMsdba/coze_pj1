#!/usr/bin/env python3
"""
SVG 页面写入工具 - 将 LLM 生成的 SVG 代码写入文件

用于 ppt-master 工作流的 Step 5: SVG 页面生成
"""

import os
import re
from pathlib import Path
from typing import Optional
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context


def _normalize_svg_filename(filename: str) -> str:
    """标准化 SVG 文件名，移除非法字符"""
    # 移除非字母数字字符（保留中文、字母、数字、下划线、连字符）
    name = re.sub(r'[^\w\u4e00-\u9fff\-]', '_', filename)
    # 移除连续的下划线
    name = re.sub(r'_+', '_', name)
    # 确保以 .svg 结尾
    if not name.lower().endswith('.svg'):
        name += '.svg'
    return name


def _create_svg_file(project_path: str, page_num: int, title: str, svg_content: str) -> str:
    """
    创建 SVG 文件
    
    Args:
        project_path: 项目路径
        page_num: 页码
        title: 页面标题
        svg_content: SVG 内容
    
    Returns:
        创建的文件路径
    """
    # 确保 svg_output 目录存在
    svg_dir = Path(project_path) / "svg_output"
    svg_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名
    filename = f"{page_num:02d}_{title}.svg"
    filename = _normalize_svg_filename(filename)
    file_path = svg_dir / filename
    
    # 写入文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(svg_content.strip())
    
    return str(file_path)


@tool
def write_svg_page(
    project_path: str,
    page_num: int,
    title: str,
    svg_content: str
) -> str:
    """将 SVG 代码写入 SVG 文件
    
    用于 ppt-master 工作流的 Step 5: SVG 页面生成。
    将 LLM 生成的 SVG 代码写入 svg_output 目录。
    
    Args:
        project_path: 项目路径（必需）
        page_num: 页码，从 1 开始（必需）
        title: 页面标题，用于生成文件名（必需）
        svg_content: SVG 代码内容（必需）
    
    Returns:
        写入成功信息，包含文件路径
    """
    ctx = request_context.get()
    
    try:
        # 验证参数
        if not project_path:
            return "错误: project_path 不能为空"
        
        if not os.path.exists(project_path):
            return f"错误: 项目路径不存在: {project_path}"
        
        if page_num < 1:
            return "错误: page_num 必须大于等于 1"
        
        if not title:
            return "错误: title 不能为空"
        
        if not svg_content:
            return "错误: svg_content 不能为空"
        
        if '<?xml' not in svg_content and '<svg' not in svg_content:
            return "错误: svg_content 不是有效的 SVG 内容"
        
        # 创建 SVG 文件
        file_path = _create_svg_file(project_path, page_num, title, svg_content)
        
        return f"SVG 页面写入成功！\n路径: {file_path}\n页码: {page_num:02d}\n标题: {title}"
    
    except Exception as e:
        return f"SVG 写入失败: {str(e)}"


@tool
def batch_write_svg_pages(
    project_path: str,
    pages: str
) -> str:
    """批量写入多个 SVG 页面
    
    用于一次性写入多个 SVG 页面。
    
    Args:
        project_path: 项目路径（必需）
        pages: 页面数据，JSON 格式的列表，每个元素包含 page_num, title, svg_content
    
    Returns:
        写入结果统计
    """
    ctx = request_context.get()
    
    try:
        import json
        
        if not project_path:
            return "错误: project_path 不能为空"
        
        if not os.path.exists(project_path):
            return f"错误: 项目路径不存在: {project_path}"
        
        # 解析 JSON 数据
        try:
            pages_data = json.loads(pages)
        except json.JSONDecodeError as e:
            return f"错误: pages 格式不正确，JSON 解析失败: {e}"
        
        if not isinstance(pages_data, list):
            return "错误: pages 必须是数组格式"
        
        if len(pages_data) == 0:
            return "错误: pages 数组不能为空"
        
        # 批量写入
        success_count = 0
        failed_pages = []
        
        for i, page in enumerate(pages_data):
            if not isinstance(page, dict):
                failed_pages.append(f"第 {i+1} 项: 不是对象格式")
                continue
            
            page_num = page.get('page_num')
            title = page.get('title', f'page_{page_num}')
            svg_content = page.get('svg_content', '')
            
            if not page_num:
                failed_pages.append(f"第 {i+1} 项: 缺少 page_num")
                continue
            
            if not svg_content:
                failed_pages.append(f"第 {i+1} 项: 缺少 svg_content")
                continue
            
            try:
                _create_svg_file(project_path, page_num, title, svg_content)
                success_count += 1
            except Exception as e:
                failed_pages.append(f"第 {i+1} 项 (页码 {page_num}): {e}")
        
        # 生成报告
        result = f"批量写入完成\n成功: {success_count}/{len(pages_data)} 页"
        
        if failed_pages:
            result += f"\n失败列表:\n" + "\n".join(failed_pages)
        
        return result
    
    except Exception as e:
        return f"批量写入失败: {str(e)}"


def get_tools():
    """获取所有 SVG 写入相关工具"""
    return [write_svg_page, batch_write_svg_pages]

"""
PPT Master Agent - 智能 PPT 生成助手
严格遵循 ppt-master 工作流程
"""
import os
import json
from typing import Annotated
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
from coze_coding_utils.runtime_ctx.context import default_headers
from storage.memory.memory_saver import get_memory_saver

# 配置文件路径
LLM_CONFIG = "config/agent_llm_config.json"


class AgentState(MessagesState):
    """Agent 状态定义"""
    messages: Annotated[list[AnyMessage], add_messages]


def get_tools():
    """获取所有工具"""
    from tools.ppt_master_tools import (
        pdf_to_markdown, doc_to_markdown, web_to_markdown,
        init_project, validate_project, export_pptx,
        finalize_svg, split_markdown, upload_pptx,
        write_svg_page, batch_write_svg_pages, grade_homework_tool
    )
    from tools.jiaoan_pdf import jiaoan_pdf
    return [
        pdf_to_markdown, doc_to_markdown, web_to_markdown,
        init_project, validate_project, export_pptx,
        finalize_svg, split_markdown, upload_pptx,
        jiaoan_pdf, write_svg_page, batch_write_svg_pages,
        grade_homework_tool
    ]


def build_agent(ctx=None):
    """构建 PPT Master Agent"""
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)

    api_key = os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")
    base_url = os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")

    llm = ChatOpenAI(
        model=cfg['config'].get("model"),
        api_key=api_key,
        base_url=base_url,
        temperature=cfg['config'].get('temperature', 0.7),
        streaming=True,
        timeout=cfg['config'].get('timeout', 600),
        extra_body={
            "thinking": {
                "type": cfg['config'].get('thinking', 'disabled')
            }
        },
        default_headers=default_headers(ctx) if ctx else {}
    )

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=get_tools(),
        checkpointer=get_memory_saver(),
        state_schema=AgentState,
    )

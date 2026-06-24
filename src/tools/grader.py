"""
作业批改工具 - 批改核心模块
使用 LLM 对作业进行智能批改
"""

import json
import os
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from coze_coding_utils.runtime_ctx.context import default_headers


def grade_homework(
    homework: Dict[str, Any],
    answers: Dict[str, Any],
    rubrics: Dict[str, Any]
) -> Dict[str, Any]:
    """
    使用 LLM 对学生作业进行批改

    Args:
        homework: 学生作业内容
        answers: 标准答案
        rubrics: 评分标准

    Returns:
        批改结果
    """
    api_key = os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")
    base_url = os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")

    llm = ChatOpenAI(
        model="doubao-seed-2-0-pro-260215",
        api_key=api_key,
        base_url=base_url,
        temperature=0.3,
        timeout=120,
        default_headers=default_headers()
    )

    homework_content = homework.get("content", "")
    answer_content = answers.get("content", "") if answers else ""
    rubric_content = rubrics.get("content", "") if rubrics else ""

    # 构建 prompt
    prompt = f"""你是专业的作业批改助手。请根据标准答案和评分标准对学生作业进行批改。

## 学生作业
{homework_content}

## 标准答案
{answer_content}

## 评分标准
{rubric_content}

## 批改要求
1. 逐题批改，给出每题的得分和评价
2. 识别学生答案中的正确部分和错误部分
3. 给出具体的改进建议
4. 计算总分和等级

## 输出格式
请严格按照以下 JSON 格式输出，不要包含其他内容：
{{
    "student_name": "学生姓名",
    "student_id": "学号",
    "total_score": 总分,
    "grade": "等级(A/B/C/D)",
    "question_scores": {{
        "题目1": {{
            "score": 得分,
            "max_score": 满分,
            "correct_parts": ["正确的部分"],
            "wrong_parts": ["错误的部分"],
            "feedback": "总体评价",
            "suggestions": ["改进建议"]
        }},
        ...
    }},
    "overall_feedback": "整体评价",
    "common_mistakes": ["常见错误"],
    "improvement_suggestions": ["总体改进建议"]
}}

请开始批改：
"""

    try:
        response = llm.invoke(prompt)
        result_text = response.content if hasattr(response, 'content') else str(response)

        # 尝试解析 JSON
        result_text = _extract_json(result_text)

        if result_text:
            result = json.loads(result_text)
            # 确保包含学生信息
            if not result.get("student_name"):
                result["student_name"] = homework.get("student_name", "未知学生")
            if not result.get("student_id"):
                result["student_id"] = homework.get("student_id", "")
            return result
        else:
            return _create_empty_result(homework)

    except json.JSONDecodeError as e:
        print(f"JSON 解析失败: {e}")
        return _create_empty_result(homework)
    except Exception as e:
        print(f"批改失败: {e}")
        return _create_empty_result(homework)


def _extract_json(text: str) -> str:
    """从文本中提取 JSON 内容"""
    import re

    # 尝试提取 ```json ... ``` 包裹的内容
    match = re.search(r'```json\s*([\s\S]*?)\s*```', text)
    if match:
        return match.group(1)

    # 尝试提取 ``` ... ``` 包裹的内容
    match = re.search(r'```\s*([\s\S]*?)\s*```', text)
    if match:
        return match.group(1)

    # 尝试直接解析
    return text.strip()


def _create_empty_result(homework: Dict[str, Any]) -> Dict[str, Any]:
    """创建空的批改结果"""
    return {
        "student_name": homework.get("student_name", "未知学生"),
        "student_id": homework.get("student_id", ""),
        "total_score": 0,
        "grade": "D",
        "question_scores": {},
        "overall_feedback": "批改失败",
        "common_mistakes": [],
        "improvement_suggestions": [],
        "error": "批改过程中出现错误"
    }

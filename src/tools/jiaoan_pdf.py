import re
import json
from typing import Dict
from langchain.tools import tool
from coze_coding_dev_sdk import DocumentGenerationClient, PDFConfig, DOCXConfig


def _sanitize_filename(title: str) -> str:
    """将中文标题转换为英文文件名（移除空格和特殊字符）"""
    # 移除非字母数字字符，只保留英文和下划线
    sanitized = re.sub(r'[^a-zA-Z0-9]', '_', title)
    # 移除连续的下划线
    sanitized = re.sub(r'_+', '_', sanitized)
    # 去除首尾下划线
    sanitized = sanitized.strip('_')
    # 如果为空或全是数字，添加前缀
    if not sanitized or sanitized.isdigit():
        sanitized = f"lesson_plan_{sanitized}"
    return sanitized


def _latex_to_unicode(text: str) -> str:
    """将 LaTeX 数学符号转换为 Unicode 字符"""
    # 希腊字母映射（包含变体形式）
    greek_letters = {
        r'\alpha': 'α', r'\beta': 'β', r'\gamma': 'γ', r'\delta': 'δ',
        r'\epsilon': 'ε', r'\zeta': 'ζ', r'\eta': 'η', r'\theta': 'θ',
        r'\iota': 'ι', r'\kappa': 'κ', r'\lambda': 'λ', r'\mu': 'μ',
        r'\nu': 'ν', r'\xi': 'ξ', r'\pi': 'π', r'\rho': 'ρ',
        r'\sigma': 'σ', r'\tau': 'τ', r'\upsilon': 'υ', r'\phi': 'φ',
        r'\chi': 'χ', r'\psi': 'ψ', r'\omega': 'ω',
        r'\Alpha': 'Α', r'\Beta': 'Β', r'\Gamma': 'Γ', r'\Delta': 'Δ',
        r'\Theta': 'Θ', r'\Lambda': 'Λ', r'\Xi': 'Ξ', r'\Pi': 'Π',
        r'\Sigma': 'Σ', r'\Phi': 'Φ', r'\Psi': 'Ψ', r'\Omega': 'Ω',
        # 希腊字母变体
        r'\varphi': 'φ', r'\psi': 'ψ', r'\varepsilon': 'ε',
        r'\vartheta': 'ϑ', r'\varpi': 'ϖ', r'\varrho': 'ϱ',
        r'\_varsigma': 'ς', r'\废弃物': 'ς',
    }

    # 常见符号映射（按长度排序，长在前，避免短匹配干扰）
    symbol_map = {
        # 运算符
        r'\neq': '≠', r'\ne': '≠',
        r'\geq': '≥', r'\ge': '≥',
        r'\leq': '≤', r'\le': '≤',
        r'\times': '×', r'\cdot': '·',
        r'\div': '÷', r'\over': '/',
        r'\pm': '±', r'\mp': '∓',
        r'\approx': '≈',
        r'\equiv': '≡',
        r'\propto': '∝',
        r'\ll': '≪', r'\gg': '≫',
        # 集合与逻辑
        r'\in': '∈', r'\notin': '∉', r'\ni': '∋',
        r'\subset': '⊂', r'\supset': '⊃',
        r'\subseteq': '⊆', r'\supseteq': '⊇',
        r'\cup': '∪', r'\cap': '∩',
        r'\emptyset': '∅', r'\varnothing': '∅',
        r'\forall': '∀', r'\exists': '∃', r'\nexists': '∄',
        r'\neg': '¬', r'\lnot': '¬',
        # 几何
        r'\angle': '∠', r'\perp': '⊥', r'\parallel': '∥',
        r'\triangle': '△', r'\circ': '○',
        # 箭头
        r'\rightarrow': '→', r'\to': '→',
        r'\leftarrow': '←', r'\gets': '←',
        r'\Rightarrow': '⇒', r'\implies': '⇒',
        r'\Leftarrow': '⇐', r'\impliedby': '⇐',
        r'\leftrightarrow': '↔',
        r'\Leftrightarrow': '⇔', r'\iff': '⇔',
        r'\uparrow': '↑', r'\downarrow': '↓',
        r'\mapsto': '↦', r'\longmapsto': '↦',
        # 微积分与数学分析
        r'\int': '∫', r'\iint': '∬', r'\iiint': '∭', r'\oint': '∮',
        r'\partial': '∂',
        r'\nabla': '∇',
        r'\infty': '∞',
        r'\lim': 'lim',
        # 常用函数
        r'\max': 'max', r'\min': 'min',
        r'\sin': 'sin', r'\cos': 'cos', r'\tan': 'tan',
        r'\cot': 'cot', r'\sec': 'sec', r'\csc': 'csc',
        r'\arcsin': 'arcsin', r'\arccos': 'arccos', r'\arctan': 'arctan',
        r'\sinh': 'sinh', r'\cosh': 'cosh', r'\tanh': 'tanh',
        r'\log': 'log', r'\ln': 'ln', r'\lg': 'lg',
        r'\exp': 'exp',
        # 求和与求积
        r'\sum': '∑', r'\prod': '∏', r'\coprod': '∐',
        # 其他符号
        r'\sqrt': '√',
        r'\dots': '...', r'\cdots': '···',
        r'\vdots': '⋮', r'\ddots': '⋱',
        r'\prime': '′', r'\dprime': '″',
        r'\hbar': 'ℏ', r'\ell': 'ℓ',
        r'\Re': 'ℜ', r'\Im': 'ℑ',
        r'\aleph': 'ℵ', r'\wp': '℘',
    }

    # 微分符号处理
    differential_symbols = {
        r'\dx': 'dx', r'\dy': 'dy', r'\dt': 'dt', r'\dz': 'dz',
        r'\du': 'du', r'\dv': 'dv', r'\dw': 'dw',
        r'\dp': 'dp', r'\dq': 'dq',
        r'\diff': 'd', r'\differential': 'd',
    }

    # 应用希腊字母映射（按 key 长度降序排列，避免部分匹配）
    sorted_greek = sorted(greek_letters.items(), key=lambda x: -len(x[0]))
    for latex, char in sorted_greek:
        text = text.replace(latex, char)

    # 应用符号映射（按 key 长度降序排列）
    sorted_symbols = sorted(symbol_map.items(), key=lambda x: -len(x[0]))
    for latex, char in sorted_symbols:
        text = text.replace(latex, char)

    # 应用微分符号
    sorted_diff = sorted(differential_symbols.items(), key=lambda x: -len(x[0]))
    for latex, char in sorted_diff:
        text = text.replace(latex, char)

    # 处理分数 - 使用递归方式处理嵌套的 {}
    def replace_frac(match):
        numerator = match.group(1)
        denominator = match.group(2)
        # 如果分子或分母本身包含 \frac，递归处理
        if '\\frac' in numerator:
            numerator = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}',
                              lambda m: f'({replace_frac(m)})/({m.group(2)})', numerator)
        if '\\frac' in denominator:
            denominator = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}',
                                lambda m: f'({replace_frac(m)})/({m.group(2)})', denominator)
        return f'({numerator})/({denominator})'

    text = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', replace_frac, text)

    # 处理带嵌套的根号
    def replace_sqrt(match):
        content = match.group(1)
        # 简单处理，保留括号
        return f'√({content})'

    text = re.sub(r'\\sqrt\{([^{}]*)\}', replace_sqrt, text)

    # 处理上标 - 优先处理 ^{...}，再处理 ^x
    text = re.sub(r'\^\{([^}]+)\}', r'^(\1)', text)
    text = re.sub(r'\^(\d+)', r'^\1', text)
    text = re.sub(r'\^([a-zA-Z])', r'^\1', text)

    # 处理下标
    text = re.sub(r'_\{([^}]+)\}', r'_\1', text)
    text = re.sub(r'_(\d+)', r'_\1', text)
    text = re.sub(r'_([a-zA-Z])', r'_\1', text)

    # 处理括号和空格
    text = text.replace(r'\left', '').replace(r'\right', '')
    text = text.replace(r'\big', '').replace(r'\Big', '')

    # 清理多余的空白
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()

    return text


def _clean_math_formula(formula: str) -> str:
    """清理数学公式：去 $ 符号并转换 LaTeX"""
    # 去掉首尾的 $ 符号
    formula = formula.strip()
    if formula.startswith('$$') and formula.endswith('$$'):
        formula = formula[2:-2].strip()
    elif formula.startswith('$') and formula.endswith('$'):
        formula = formula[1:-1].strip()
    
    # 转换 LaTeX 为 Unicode
    return _latex_to_unicode(formula)


def _clean_markdown(content: str) -> str:
    """清理 Markdown 内容，保留标题层级、列表结构、数学公式"""
    lines = content.split('\n')
    cleaned_lines = []
    
    for line in lines:
        original_line = line
        
        # 处理行内格式（先保护数学公式）
        math_fragments = []
        def protect_math(match):
            math_fragments.append(match.group(0))
            return f"__MATH_{len(math_fragments)-1}__"
        
        line = re.sub(r'\$\$[\s\S]+?\$\$', protect_math, line)
        line = re.sub(r'\$[^$\n]+?\$', protect_math, line)
        
        # 移除 Markdown 格式符号，但保留标题和列表
        # 保留 # 标题（h1, h2, h3）
        # 保留列表标记 - * 和数字列表
        # 移除粗体和斜体 **text** -> text，*text* -> text
        line = re.sub(r'\*\*([^\*]+)\*\*', r'\1', line)
        line = re.sub(r'(?<!\*)\*([^\*\n]+)\*(?!\*)', r'\1', line)
        
        # 移除链接 [text](url) -> text
        line = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', line)
        
        # 移除图片语法
        line = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', line)
        
        # 恢复数学公式（转换 LaTeX）
        for i, fragment in enumerate(math_fragments):
            cleaned_formula = _clean_math_formula(fragment)
            line = line.replace(f"__MATH_{i}__", cleaned_formula)
        
        # 移除代码块标记（保留内容）
        line = re.sub(r'```[\s\S]*?```', '[代码块]', line)
        line = re.sub(r'`([^`]+)`', r'\1', line)
        
        # 移除水平线
        line = re.sub(r'^[\-\*]{3,}$', '', line)
        
        # 清理表格分隔符行
        line = re.sub(r'^\|[\s\-:|]+\|$', '', line)
        
        # 移除引用标记
        line = re.sub(r'^>\s*', '', line)
        
        # 添加段落分隔：如果是非空行且与前一行都是非空行，添加空行
        if line.strip():
            if cleaned_lines and cleaned_lines[-1].strip() and not cleaned_lines[-1].strip().endswith((':', '，', ',', '。', '；', ';', '、', '-', '*', '+', ')', '）', '"', '"', '】', ']')):
                cleaned_lines.append('')  # 添加空行分隔段落
        
        cleaned_lines.append(line)
    
    # 清理连续的空行（最多保留2个）
    result = []
    empty_count = 0
    for line in cleaned_lines:
        if line.strip() == '':
            empty_count += 1
            if empty_count <= 2:
                result.append(line)
        else:
            empty_count = 0
            result.append(line)
    
    return '\n'.join(result)


def _parse_markdown_content(markdown_content: str) -> Dict[str, str]:
    """从 markdown 中提取元信息"""
    result = {
        "title": "lesson_plan",  # 默认标题
        "content": markdown_content
    }
    
    # 尝试从 markdown 中提取标题
    lines = markdown_content.strip().split('\n')
    for line in lines:
        line = line.strip()
        if line.startswith('# '):
            # 提取第一个 # 标题作为文档标题
            title = line[2:].strip()
            result["title"] = _sanitize_filename(title)
            break
    
    return result


@tool
def jiaoan_pdf(markdown_content: str) -> str:
    """将 Markdown 格式的教案内容转换为 PDF 和 DOCX 文件，并返回下载链接。
    
    当智能体生成了 Markdown 格式的教案后，调用此工具可以将其转换为
    可下载的 PDF 和 DOCX 文档，方便教师打印和使用。
    
    Args:
        markdown_content: Markdown 格式的教案内容，必须是完整的教案文本
        
    Returns:
        JSON 字符串，包含 PDF 和 DOCX 的下载链接
        格式: {"pdf_url": "xxx", "docx_url": "xxx"}
    """
    # 解析 markdown 内容，提取标题
    parsed = _parse_markdown_content(markdown_content)
    title = parsed["title"]
    content = parsed["content"]
    
    # 清理 Markdown 格式符号，保留数学公式
    cleaned_content = _clean_markdown(content)
    
    # 初始化文档生成客户端
    pdf_config = PDFConfig(page_size="A4")
    docx_config = DOCXConfig(font_name="Noto Sans CJK SC", font_size=12)
    client = DocumentGenerationClient(
        pdf_config=pdf_config,
        docx_config=docx_config
    )
    
    # 生成 PDF 和 DOCX（SDK 会自动上传到 S3 并返回签名 URL）
    try:
        pdf_url = client.create_pdf_from_markdown(cleaned_content, title)
        docx_url = client.create_docx_from_markdown(cleaned_content, title)
        
        result = {
            "pdf_url": pdf_url,
            "docx_url": docx_url
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        # 返回错误信息
        error_result = {
            "error": f"文档生成失败: {str(e)}",
            "pdf_url": None,
            "docx_url": None
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

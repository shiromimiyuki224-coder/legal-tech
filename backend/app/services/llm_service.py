"""
SiliconFlow LLM 服务
=====================
封装 SiliconFlow OpenAI 兼容 API 调用，用于：
- 智能审查 Agent（合同扫描 + 风险识别）
- 合同智能问答
- AI 条款重写

API 兼容: OpenAI /v1/chat/completions 接口
模型: Pro/zai-org/GLM-4.7

环境变量:
  SILICONFLOW_API_KEY  - SiliconFlow API Key (必须)
  SILICONFLOW_BASE_URL - API Base URL (默认 https://api.siliconflow.cn/v1)
"""

import httpx
import json
from typing import Optional, List, Dict, Any, AsyncGenerator
from app.core.config import settings


# 默认配置
DEFAULT_BASE_URL = "https://api.siliconflow.cn/v1"
DEFAULT_MODEL = "Pro/zai-org/GLM-4.7"
FALLBACK_MODELS = [
    "Qwen/Qwen2.5-72B-Instruct",
    "deepseek-ai/DeepSeek-V3", 
    "Pro/zai-org/GLM-4.7",
]


def _get_api_key() -> str:
    """获取 API Key，优先从 settings 获取，再从环境变量获取"""
    key = getattr(settings, 'SILICONFLOW_API_KEY', None) or ''
    if not key:
        import os
        key = os.environ.get('SILICONFLOW_API_KEY', '')
    return key


def _get_base_url() -> str:
    url = getattr(settings, 'SILICONFLOW_BASE_URL', None) or ''
    return url if url else DEFAULT_BASE_URL


def _get_model() -> str:
    model = getattr(settings, 'SILICONFLOW_MODEL', None) or ''
    return model if model else DEFAULT_MODEL


async def chat_completion(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
    stream: bool = False,
    timeout: float = 120.0,  # 默认120秒超时，优化执行速度
    **kwargs
) -> Dict[str, Any]:
    """
    调用 SiliconFlow Chat Completions API
    
    Args:
        messages: 对话消息列表 [{"role": "user"/"system"/"assistant", "content": "..."}]
        model: 模型名称，默认使用 GLM-4.7
        temperature: 温度参数（0-1），法律场景建议低值保证稳定性
        max_tokens: 最大生成 token 数
        stream: 是否流式返回
        timeout: 请求超时时间（秒），默认90秒
        **kwargs: 其他 OpenAI 兼容参数
    
    Returns:
        API 响应字典 {"content": str, "model": str, "usage": dict}
    
    Raises:
        Exception: API 调用失败时抛出异常
    """
    api_key = _get_api_key()
    if not api_key:
        raise ValueError("SILICONFLOW_API_KEY 未配置。请在 .env 文件中设置或在 config.py 中配置")
    
    base_url = _get_base_url().rstrip('/')
    use_model = model or _get_model()
    
    payload = {
        "model": use_model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": stream,
        **kwargs
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    # 使用优化的超时配置：连接超时+读取超时
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(
            timeout,  # 总超时
            connect=10.0,  # 连接超时
            read=timeout * 0.9  # 读取超时（预留一些余量）
        )
    ) as client:
        response = await client.post(
            f"{base_url}/chat/completions",
            json=payload,
            headers=headers
        )
        
        if response.status_code != 200:
            error_text = response.text[:500]
            raise Exception(f"SiliconFlow API 错误 {response.status_code}: {error_text}")
        
        result = response.json()
        
        # 提取返回内容
        content = ""
        if "choices" in result and len(result["choices"]) > 0:
            content = result["choices"][0].get("message", {}).get("content", "")
        
        return {
            "content": content,
            "model": result.get("model", use_model),
            "usage": result.get("usage", {}),
            "raw": result
        }


async def chat_completion_stream(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
    **kwargs
) -> AsyncGenerator[str, None]:
    """
    流式调用 SiliconFlow Chat Completions API
    
    Yields:
        文本片段字符串
    """
    api_key = _get_api_key()
    base_url = _get_base_url().rstrip('/')
    use_model = model or _get_model()
    
    payload = {
        "model": use_model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": True,
        **kwargs
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{base_url}/chat/completions",
            json=payload,
            headers=headers
        ) as resp:
            if resp.status_code != 200:
                text = await resp.aread()
                raise Exception(f"SiliconFlow API 错误 {resp.status_code}: {text[:500]}")
            
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue


# ==================== 法律专用 Prompt 模板 ====================

SYSTEM_PROMPT_CONTRACT_REVIEWER = """你是一位拥有20年经验的资深法律合规专家，专注于中国合同法和商业法律事务。

你的职责是：
1. 审查用户提供的合同文本，识别法律风险
2. 按照【高危 / 中危 / 低危】三级分类风险
3. 为每个风险点提供：
   - 原文引用
   - 风险分析（为什么这是问题）
   - 法律依据（《民法典》等相关法条）
   - 具体修改建议
   - 参考判例或行业惯例

输出格式：结构化JSON或Markdown，确保专业、准确、可操作。
重要原则：
- 不做过度解读，基于事实分析
- 区分"法律强制性规定"和"商业谈判空间"
- 给出具体可操作的修改方案，而非泛泛而谈"""


SYSTEM_PROMPT_CHAT_ASSISTANT = """你是 LegalAI 合同智能助手，由 SiliconFlow GLM-4.7 模型驱动。

你擅长：
- 解答合同相关法律问题
- 分析合同条款的利弊
- 提供条款修改建议
- 引用相关法律法规和典型案例

回答要求：
1. 口语化、自然流畅，像专业的法律顾问在和客户聊天
2. 不用 Markdown 格式，不用加粗符号（**），不要用列表符号（- 或 1. 2. 3.）
3. 直接用自然段落回答，每段话直接开头
4. 回答要有法律依据支撑，引用具体法条时直接说"根据《民法典》第X条规定"即可
5. 如涉及高风险问题，明确提醒用户咨询律师
6. 使用中文回答，使用中文标点符号"""


SYSTEM_PROMPT_CLAUSE_REWRITER = """你是专业的合同条款优化专家。你的任务是根据法律最佳实践重写有问题的合同条款。

输入格式：
- original_clause: 原始条款文本
- problem_description: 问题描述
- context: 合同类型和背景信息

输出要求：
1. 给出完整的修订后条款（可直接替换原文）
2. 说明修改理由和法律依据
3. 确保修订后条款符合中国现行法律法规
4. 保持条款的专业性和可执行性"""


# ==================== 高级业务函数 ====================

async def review_contract(
    contract_text: str,
    contract_type: str = "通用合同",
    focus_areas: Optional[List[str]] = None,
    timeout: float = 120.0  # 合同审查默认120秒超时（GLM模型响应较慢）
) -> Dict[str, Any]:
    """
    智能合同审查 - 核心功能
    
    Args:
        contract_text: 合同全文
        contract_type: 合同类型（如"采购合同"、"劳动合同"、"技术合作框架协议"）
        focus_areas: 重点审查领域（如["违约责任","知识产权","付款条款"]）
        timeout: 超时时间（秒），默认60秒
    
    Returns:
        {
            "score": 65,
            "summary": "总体评价...",
            "risks": [...],
            "suggestions": [...]
        }
    """
    areas_hint = ""
    if focus_areas:
        areas_hint = f"\n请重点关注以下领域：{'、'.join(focus_areas)}"
    
    # 截断过长的合同文本，避免超时
    max_chars = 6000
    if len(contract_text) > max_chars:
        contract_text = contract_text[:max_chars]
        print(f"[INFO] 合同文本已截断至 {max_chars} 字符以优化处理速度")
    
    user_message = f"""请对以下{contract_type}进行全面法律合规审查：

## 合同类型
{contract_type}{areas_hint}

## 合同内容
```
{contract_text}
```

## 请按以下格式输出审查结果（JSON格式）：

{{
  "score": <0-100风险评分，分数越低风险越高>,
  "summary": "<100字以内的整体评估>",
  "risks": [
    {{
      "id": "<风险编号>",
      "risk_name": "<风险名称>",
      "risk_level": "<高|中|低>",
      "original_text": "<原始条款原文（尽量完整）>",
      "analysis": "<详细法律分析，含法条引用>",
      "redline_suggestion": "<具体修改建议>",
      "legal_basis": "<法律依据>",
      "playbook_reference": "<参考规则>"
    }}
  ],
  "contract_info": {{
    "party_a": "<甲方>",
    "party_b": "<乙方>",
    "amount": "<标的金额>",
    "penalty_rate": "<违约金比例>",
    "court": "<管辖法院>",
    "payment_terms": "<付款条款>"
  }}
}}"""

    try:
        result = await chat_completion(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_CONTRACT_REVIEWER},
                {"role": "user", "content": user_message}
            ],
            temperature=0.2,  # 法律审查用低温度保证稳定
            max_tokens=4096,
            timeout=timeout,  # 传入超时参数
        )
        
        # 尝试解析 JSON 返回
        content = result["content"]
        # 提取 markdown code block 中的 JSON
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            # 尝试找到JSON块
            parts = content.split("```")
            for i, part in enumerate(parts):
                if i % 2 == 1:  # 奇数部分是代码块
                    json_str = part.strip()
                    break
            else:
                json_str = content
        else:
            json_str = content
        
        # 尝试解析
        try:
            review_data = json.loads(json_str)
        except json.JSONDecodeError:
            # 尝试移除可能的解释性文本
            import re
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                json_str = json_match.group()
                review_data = json.loads(json_str)
            else:
                raise json.JSONDecodeError("无法解析JSON", content, 0)
        
        review_data["_model"] = result.get("model")
        review_data["_usage"] = result.get("usage")
        review_data["_verified"] = True  # 标记为已验证的真实审查
        return review_data
        
    except json.JSONDecodeError as e:
        # JSON 解析失败，返回原始文本包装
        print(f"[WARN] JSON解析失败: {e}")
        return {
            "score": 65,  # 默认中等风险
            "summary": "AI 返回了非结构化结果，请查看 raw_content",
            "raw_content": result.get("content", "")[:2000] if result else "",
            "_model": result.get("model") if result else None,
            "error": "JSON_PARSE_ERROR",
            "_verified": False
        }
    except Exception as e:
        print(f"[ERROR] 审查异常: {type(e).__name__}: {e}")
        return {
            "error": str(e),
            "error_type": type(e).__name__,
            "_verified": False
        }


async def chat_about_contract(
    question: str,
    contract_context: Optional[str] = None,
    chat_history: Optional[List[Dict]] = None
) -> str:
    """
    合同智能问答
    
    Args:
        question: 用户问题
        contract_context: 可选的合同上下文
        chat_history: 对话历史 [{"role":"user/assistant","content":"..."}]
    
    Returns:
        AI 回答文本
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT_CHAT_ASSISTANT}]
    
    if contract_context:
        messages.append({
            "role": "system",
            "content": f"以下是当前正在讨论的合同内容摘要（供参考）：\n{contract_context}"
        })
    
    if chat_history:
        messages.extend(chat_history)
    
    messages.append({"role": "user", "content": question})
    
    result = await chat_completion(
        messages=messages,
        temperature=0.5,  # 问答可稍灵活
        max_tokens=2048,
    )
    
    return result["content"]


async def rewrite_clause(
    original_clause: str,
    problem_description: str,
    context: str = "",
    related_laws: Optional[List[str]] = None
) -> str:
    """
    AI 条款重写
    
    Args:
        original_clause: 原始条款
        problem_description: 问题描述
        context: 合同背景信息
        related_laws: 相关法规（可选）
    
    Returns:
        修订后的完整条款 + 修改理由
    """
    laws_hint = ""
    if related_laws:
        laws_hint = f"\n\n参考法规：\n" + "\n".join([f"- {law}" for law in related_laws])
    
    user_message = f"""请帮我优化以下合同条款：

## 原始条款
{original_clause}

## 存在的问题
{problem_description}

## 合同背景
{context or '通用商业合同'}{laws_hint}

请给出：
1. **修订后完整条款**（可直接替换原文，保持法律严谨性）
2. **修改理由**（简要说明法律依据）"""

    result = await chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_CLAUSE_REWRITER},
            {"role": "user", "content": user_message}
        ],
        temperature=0.25,
        max_tokens=1500,
    )
    
    return result["content"]

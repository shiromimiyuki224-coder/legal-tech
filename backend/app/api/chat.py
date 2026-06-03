from fastapi import APIRouter, HTTPException
from app.schemas.document import ChatRequest, ChatResponse, DeliSearchRequest
import httpx
import asyncio

router = APIRouter(prefix="/api/v1", tags=["AI对话"])

# 得理法律 API 配置
DELI_LEGAL_BASE_URL = "https://openapi.delilegal.com"
DELI_LEGAL_APPID = "QthdBErlyaYvyXul"
DELI_LEGAL_SECRET = "EC5D455E6BD348CE8E18BE05926D2EBE"


@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(request: ChatRequest):
    """
    AI 对话 - 集成 SiliconFlow GLM-4.7 模型
    优先调用真实 LLM API，若未配置则返回提示信息。
    """
    try:
        from app.services.llm_service import chat_about_contract, _get_api_key

        api_key = _get_api_key()
        if api_key:
            answer = await chat_about_contract(
                question=request.question or request.message or "",
                contract_context=None,
                chat_history=None
            )
            return {"reply": answer, "source_quotes": []}
        else:
            return {
                "reply": f"收到您的问题：{request.question or request.message}\n\n"
                          "⚠️ LLM 服务未配置（SILICONFLOW_API_KEY 为空）。\n"
                          "请在 .env 文件中设置 SILICONFLOW_API_KEY 以启用 AI 功能。",
                "source_quotes": []
            }
    except ImportError:
        return {
            "reply": f"收到您的问题：{request.question or request.message}\n\n"
                      "⚠️ LLM 服务依赖未安装。请执行: pip install httpx",
            "source_quotes": []
        }
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        print(f"[DEBUG] LLM 调用异常: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"LLM 服务错误: {str(e)}")


@router.post("/chat/review")
async def review_contract_ai(request: ChatRequest):
    """
    智能合同审查 - 使用 GLM-4.7 模型扫描合同并给出具体建议

    POST /api/v1/chat/review
    Body: {"question": "合同全文内容..."}
    """
    try:
        from app.services.llm_service import review_contract, _get_api_key
        if not _get_api_key():
            raise HTTPException(status_code=503, detail="LLM 未配置，请在 .env 设置 SILICONFLOW_API_KEY")

        result = await review_contract(
            contract_text=request.question,
            contract_type="通用合同",
        )
        if result.get("error") and result.get("error_type") == "JSON_PARSE_ERROR":
            return {"success": True, "review": None, "raw_content": result.get("raw_content")}
        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])
        return {"success": True, "review": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"合同审查失败: {str(e)}")


@router.post("/chat/rewrite")
async def rewrite_clause_ai(request: ChatRequest):
    """
    AI 条款重写 - 使用 GLM-4.7 模型优化条款

    POST /api/v1/chat/rewrite
    Body: {"message": "原始条款|问题描述"} (用 | 分隔)
    或 Body: {"question": "完整描述..."}
    """
    try:
        from app.services.llm_service import rewrite_clause, _get_api_key
        if not _get_api_key():
            raise HTTPException(status_code=503, detail="LLM 未配置，请在 .env 设置 SILICONFLOW_API_KEY")

        # 支持两种输入格式：message(管道符分隔) 或 question(完整描述)
        text = getattr(request, 'message', None) or request.question or ""
        if "|" in text and len(text.split("|")) >= 2:
            parts = text.split("|", 1)
            original = parts[0].strip()
            problem = parts[1].strip()
        else:
            original = request.question[:200]
            problem = "请优化此条款使其更加公平合理"

        result = await rewrite_clause(
            original_clause=original,
            problem_description=problem,
        )
        return {"success": True, "rewritten": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"条款重写失败: {str(e)}")


def _try_extract_cases(raw_result):
    """
    从得理API原始返回中提取案例列表。
    
    已验证的真实响应结构(2024-04-19):
      {success: true, code: 0, msg: "",
       body: {queryId: "...", totalCount: NNN, totalPage: N, data: [{title: ..., content: ...}]}}
    
    返回 (cases_list, total_count) 或 (None, 0)
    """
    if not raw_result or not isinstance(raw_result, dict):
        return None, 0

    # 检查 API 层面是否成功
    if not raw_result.get("success") and raw_result.get("code", 0) != 0:
        return None, 0

    # 从 body 中提取（主要路径）
    body = raw_result.get("body")
    if isinstance(body, dict) and body.get("data"):
        items = body["data"]
        if isinstance(items, list) and len(items) > 0:
            total = body.get("totalCount") or body.get("total") or len(items)
            return items, int(total)

    # 兼容其他可能路径
    for body_key in ("data", "result", "Data"):
        val = raw_result.get(body_key)
        if isinstance(val, dict):
            for dk in ("data", "list", "records", "items"):
                items = val.get(dk)
                if isinstance(items, list) and len(items) > 0:
                    return items, val.get("total", val.get("totalCount", len(items)))
        elif isinstance(val, list) and len(val) > 0:
            return val, len(val)

    return None, 0


@router.post("/deli/case")
async def search_case(request: DeliSearchRequest):
    """
    调用得理法律 API - 搜索法律案例。
    使用已验证的有效格式，只请求一次避免超时。
    """
    print(f"[DEBUG] ===== 收到案例搜索请求 =====")
    print(f"[DEBUG] keywords={request.keywords}, page_no={request.page_no}, page_size={request.page_size}")

    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/queryListCase"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }

    # 将前端传入的关键词转为字符串
    keyword_str = ",".join(request.keywords) if isinstance(request.keywords, list) else str(request.keywords or "合同纠纷")

    # ✅ 使用已验证的有效格式（keywords 数组格式）
    payload = {
        "pageNo": request.page_no or 1,
        "pageSize": request.page_size or 5,
        "condition": {"keywords": [kw.strip() for kw in keyword_str.split(",")]}
    }

    print(f"[DEBUG] Payload: {payload}")

    try:
        # 较短的超时时间，避免长时间等待
        async with httpx.AsyncClient(timeout=httpx.Timeout(12.0, connect=5.0)) as client:
            response = await client.post(url, json=payload, headers=headers)
            print(f"[DEBUG] 状态码: {response.status_code}")

            raw_result = response.json()
            print(f"[DEBUG] 原始响应: success={raw_result.get('success')}, code={raw_result.get('code')}")

            # 用兼容性提取器解析结果
            cases_data, total = _try_extract_cases(raw_result)

            if cases_data and len(cases_data) > 0:
                print(f"[DEBUG] ✅ 成功！提取到 {total} 条真实案例")
                return {
                    "success": True,
                    "data": {
                        "body": {
                            "data": cases_data,
                            "total": total
                        }
                    }
                }
            else:
                # API 返回了数据但格式不匹配，返回空结果
                print(f"[DEBUG] ⚠️ API返回有效但无案例数据")
                return {
                    "success": True,
                    "data": {
                        "body": {
                            "data": [],
                            "total": 0,
                            "_reason": "API返回空结果或格式不匹配"
                        }
                    }
                }

    except httpx.TimeoutException as e:
        print(f"[DEBUG] ❌ 请求超时: {e}")
        raise HTTPException(status_code=504, detail="案例搜索超时，请稍后重试")
    except httpx.HTTPStatusError as e:
        print(f"[DEBUG] ❌ HTTP错误 {e.response.status_code}: {e.response.text[:200]}")
        raise HTTPException(status_code=502, detail=f"案例搜索失败")
    except Exception as e:
        print(f"[DEBUG] ❌ 异常: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"案例搜索异常")


@router.post("/deli/law")
async def search_law(request: DeliSearchRequest):
    """
    调用得理法律 API - 搜索法律法规
    优化：单次请求 + 快速超时，避免用户等待
    """
    print(f"[DEBUG] 收到法规搜索请求: keywords={request.keywords}")
    
    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/queryListLaw"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }
    
    # 使用已验证的keywords数组格式（与案例API相同）
    keyword_str = ",".join(request.keywords) if isinstance(request.keywords, list) else str(request.keywords or "合同法")
    
    payload = {
        "pageNo": request.page_no or 1,
        "pageSize": request.page_size or 5,
        "condition": {"keywords": [kw.strip() for kw in keyword_str.split(",")]}
    }
    
    print(f"[DEBUG] Payload: {payload}")
    
    try:
        # 较短超时，避免长时间等待
        async with httpx.AsyncClient(timeout=httpx.Timeout(12.0, connect=5.0)) as client:
            response = await client.post(url, json=payload, headers=headers)
            print(f"[DEBUG] 状态码: {response.status_code}")
            
            raw_result = response.json()
            print(f"[DEBUG] 原始响应: success={raw_result.get('success')}, code={raw_result.get('code')}")
            
            # 使用兼容性提取器解析结果
            is_api_ok = raw_result.get("success") and raw_result.get("code", 0) == 0
            body = (raw_result.get("body") or {}) if isinstance(raw_result.get("body"), dict) else {}
            items = body.get("data") if isinstance(body, dict) else None
            
            if is_api_ok and isinstance(items, list) and len(items) > 0:
                total = body.get("totalCount") or body.get("total") or len(items)
                print(f"[DEBUG] ✅ 成功！找到 {total} 条真实法规")
                return {
                    "success": True,
                    "data": {
                        "body": {
                            "data": items,
                            "total": total
                        }
                    }
                }
            else:
                # API返回有效但无数据，返回空结果（不再使用mock兜底）
                print(f"[DEBUG] ⚠️ API返回有效但无法规数据")
                return {
                    "success": True,
                    "data": {
                        "body": {
                            "data": [],
                            "total": 0,
                            "_source": "deli_api"
                        }
                    }
                }
                
    except httpx.TimeoutException as e:
        print(f"[DEBUG] ❌ 请求超时: {e}")
        raise HTTPException(status_code=504, detail="法规搜索超时，请稍后重试")
    except httpx.HTTPStatusError as e:
        print(f"[DEBUG] ❌ HTTP错误 {e.response.status_code}: {e.response.text[:200]}")
        raise HTTPException(status_code=502, detail=f"法规搜索失败")
    except Exception as e:
        print(f"[DEBUG] ❌ 异常: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"法规搜索异常")


@router.get("/deli/law/detail")
async def get_law_detail(law_id: str, merge: bool = True):
    """
    调用得理法律 API - 获取法规详情
    """
    print(f"[DEBUG] 收到法规详情请求: law_id={law_id}")
    
    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/lawInfo"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }
    params = {
        "lawId": law_id,
        "merge": merge
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()
            result = response.json()

            if result.get("success"):
                return {
                    "success": True,
                    "data": result.get("body", {})
                }
            else:
                raise Exception(result.get("msg", "获取法规详情失败"))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取法规详情失败: {str(e)}")


@router.get("/test/deli")
async def test_deli_api():
    """
    测试得理法律 API 连接（直接在浏览器访问测试）
    """
    print("[TEST] 开始测试得理法律 API...")
    
    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/queryListLaw"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }
    
    test_results = {}
    
    # 测试多种方式
    test_payloads = [
        {
            "name": "way1_str_title",
            "payload": {
                "pageNo": 1,
                "pageSize": 3,
                "condition": {
                    "keywords": "合同",
                    "fieldName": "title"
                }
            }
        },
        {
            "name": "way2_arr_fulltext",
            "payload": {
                "pageNo": 1,
                "pageSize": 3,
                "condition": {
                    "keywords": ["合同法"],
                    "fieldName": "fulltext"
                }
            }
        },
        {
            "name": "way3_str_semantic",
            "payload": {
                "pageNo": 1,
                "pageSize": 3,
                "condition": {
                    "keywords": "民法",
                    "fieldName": "semantic"
                }
            }
        },
        {
            "name": "way4_str_no_field",
            "payload": {
                "pageNo": 1,
                "pageSize": 3,
                "condition": {
                    "keywords": "合同"
                }
            }
        }
    ]
    
    for test in test_payloads:
        print(f"[TEST] 测试 {test['name']}...")
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=test['payload'], headers=headers)
                result = response.json()
                test_results[test['name']] = {
                    "payload": test['payload'],
                    "status_code": response.status_code,
                    "response": result
                }
                print(f"[TEST] {test['name']} 完成")
        except Exception as e:
            test_results[test['name']] = {"error": str(e)}
            print(f"[TEST] {test['name']} 错误: {str(e)}")
    
    return test_results

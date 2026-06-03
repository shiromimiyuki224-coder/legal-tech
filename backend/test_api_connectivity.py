#!/usr/bin/env python3
"""
LegalAI API 连通性测试脚本
============================
测试内容：
1. 得理法律 - 法规检索 API 连通性
2. 得理法律 - 案例检索 API 连通性
3. 后端服务健康检查
4. 验证返回数据是否为真实数据（非模拟）

运行方式：
    cd backend
    python test_api_connectivity.py

或直接：
    python backend/test_api_connectivity.py
"""

import asyncio
import httpx
import json
import sys
from datetime import datetime
from typing import Any

# ==================== 配置 ====================
DELI_BASE_URL = "https://openapi.delilegal.com"
DELI_APPID = "QthdBErlyaYvyXul"
DELI_SECRET = "EC5D455E6BD348CE8E18BE05926D2EBE"

BACKEND_URL = "http://127.0.0.1:8000"

# 测试关键词
TEST_KEYWORDS_LAW = ["民法典", "合同法"]
TEST_KEYWORDS_CASE = ["合同纠纷", "违约责任"]

# ANSI 颜色代码
G = "\033[92m"   # 绿色
R = "\033[91m"   # 红色
Y = "\033[93m"   # 黄色
B = "\033[94m"   # 蓝色
M = "\033[95m"   # 紫色
C = "\033[96m"   # 青色
BOLD = "\033[1m"
RESET = "\033[0m"


def log(title: str, color: str = B):
    print(f"\n{color}{'='*60}{RESET}")
    print(f"{color}{BOLD}  {title}{RESET}")
    print(f"{color}{'='*60}{RESET}")


def ok(msg: str):
    print(f"  {G}[OK]{RESET} {msg}")


def fail(msg: str):
    print(f"  {R}[FAIL]{RESET} {msg}")


def warn(msg: str):
    print(f"  {Y}[WARN]{RESET} {msg}")


def info(msg: str):
    print(f"  {C}[INFO]{RESET} {msg}")


def is_real_data(data: dict) -> tuple[bool, str]:
    """
    检查返回数据是否为真实数据（非模拟/空数据）

    已确认的真实API响应(2024-04-19):
      案例: {success:true, body:{totalCount:137102257, data:[{title:"...", content:"..."}]}}
      法规: (待验证)
    """
    if not data:
        return False, "响应为空"

    # 检查是否是模拟数据标记
    raw_str = json.dumps(data, ensure_ascii=False)
    if "_mock" in raw_str or "模拟数据" in raw_str or "典型案例" in raw_str:
        return False, "检测到模拟数据标记 (_mock / 模拟数据)"

    if data.get("success") is False:
        code = data.get("code", 0)
        msg = data.get("msg", "")
        if code == 9999 or msg == "default system error":
            return False, f"API系统错误(code=9999): {msg}"
        return False, f"API 返回错误: code={code}, msg={msg}"

    # 尝试提取数据列表 — 适配已验证的真实响应结构: body.data[].title
    body = data.get("body")
    if isinstance(body, dict):
        items = body.get("data") or body.get("list") or body.get("records") or body.get("items")
        total_count = body.get("totalCount") or body.get("total") or body.get("count")
        if isinstance(items, list) and len(items) > 0:
            first = items[0]
            if isinstance(first, dict):
                # 真实数据有 title/content/caseNumber/lawName 等
                real_keys = [k for k in ("title", "content", "caseNumber", "case_number",
                                          "court", "lawName", "publisherName", "lawsId", "lawId")
                             if first.get(k)]
                if len(real_keys) >= 1:
                    return True, f"真实数据! {len(items)}条(total={total_count}), 字段:{real_keys[:4]}"
            keys_preview = list(first.keys())[:6] if isinstance(first, dict) else str(type(first))
            return False, f"数据存在但字段异常: {keys_preview}"
        
        if not items:
            return False, f"body.data 为空, body keys={list(body.keys())}"

    return False, f"无法解析: body类型={type(body)}"


async def test_backend_health(client: httpx.AsyncClient) -> dict[str, Any]:
    """测试后端服务健康状态"""
    log("1. 后端服务健康检查", B)
    results = {"status": "unknown", "latency_ms": None}
    
    try:
        start = datetime.now()
        resp = await client.get(f"{BACKEND_URL}/health", timeout=5.0)
        latency = (datetime.now() - start).total_seconds() * 1000
        results["latency_ms"] = round(latency, 1)
        
        if resp.status_code == 200:
            data = resp.json()
            ok(f"后端服务正常 | 状态码: {resp.status_code} | 延迟: {latency:.0f}ms | 响应: {data}")
            results["status"] = "healthy"
        else:
            fail(f"后端服务异常 | 状态码: {resp.status_code}")
            results["status"] = f"error_{resp.status_code}"
    except httpx.ConnectError:
        fail(f"无法连接到后端服务 ({BACKEND_URL})")
        fail("请先启动后端: cd backend && python app/main.py")
        results["status"] = "unreachable"
    except Exception as e:
        fail(f"连接异常: {type(e).__name__}: {e}")
        results["status"] = f"exception:{type(e).__name__}"
    
    return results


async def test_deli_law_direct(client: httpx.AsyncClient) -> dict[str, Any]:
    """直接调用得理法律 API - 法规检索（绕过后端）"""
    log("2. 得理法律 API - 法规检索 (直连)", M)
    
    url = f"{DELI_BASE_URL}/api/qa/v3/search/queryListLaw"
    headers = {
        "appid": DELI_APPID,
        "secret": DELI_SECRET,
        "Content-Type": "application/json",
    }
    
    # 多种 payload 格式
    payloads = [
        ("keywords字符串+title", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywords": TEST_KEYWORDS_LAW[0], "fieldName": "title"}
        }),
        ("keywords字符串+fulltext", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywords": TEST_KEYWORDS_LAW[0], "fieldName": "fulltext"}
        }),
        ("keywords数组+fulltext", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywords": TEST_KEYWORDS_LAW, "fieldName": "fulltext"}
        }),
        ("keywordArr格式", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywordArr": ",".join(TEST_KEYWORDS_LAW)}
        }),
    ]
    
    results = []
    for name, payload in payloads:
        info(f"尝试 [{name}]...")
        try:
            start = datetime.now()
            resp = await client.post(url, json=payload, headers=headers, timeout=15.0)
            latency = (datetime.now() - start).total_seconds() * 1000
            data = resp.json()
            
            info(f"状态码: {resp.status_code} | 延迟: {latency:.0f}ms")
            
            if resp.status_code == 200:
                is_real, reason = is_real_data(data)
                if is_real:
                    ok(f"[{name}] 获取到真实法规数据! | {reason}")
                    # 打印部分数据预览
                    body = data.get("body") or data.get("data")
                    if isinstance(body, dict):
                        items = body.get("data") or body.get("list") or []
                        if items:
                            first = items[0]
                            preview = {k: str(v)[:50] for k, v in list(first.items())[:6]}
                            info(f"  首条数据预览: {json.dumps(preview, ensure_ascii=False)}")
                    
                    results.append({"format": name, "success": True, "real_data": True, "data": data})
                    break  # 有一种成功即可
                else:
                    warn(f"[{name}] 未获取到真实数据: {reason}")
                    results.append({"format": name, "success": True, "real_data": False, "reason": reason})
            else:
                warn(f"[{name}] HTTP {resp.status_code}: {str(resp.text)[:200]}")
                
        except Exception as e:
            fail(f"[{name}] 异常: {type(e).__name__}: {e}")
            results.append({"format": name, "success": False, "error": str(e)})
    
    return {"results": results}


async def test_deli_case_direct(client: httpx.AsyncClient) -> dict[str, Any]:
    """直接调用得理法律 API - 案例检索（绕过后端）"""
    log("3. 得理法律 API - 案例检索 (直连)", Y)
    
    url = f"{DELI_BASE_URL}/api/qa/v3/search/queryListCase"
    headers = {
        "appid": DELI_APPID,
        "secret": DELI_SECRET,
        "Content-Type": "application/json",
    }
    
    payloads = [
        ("keywordArr_逗号分隔", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywordArr": ",".join(TEST_KEYWORDS_CASE)}
        }),
        ("keywordArr_单个关键词", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywordArr": TEST_KEYWORDS_CASE[0]}
        }),
        ("keywords字符串", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywords": TEST_KEYWORDS_CASE[0]}
        }),
        ("keywords数组", {
            "pageNo": 1, "pageSize": 3,
            "condition": {"keywords": TEST_KEYWORDS_CASE}
        }),
    ]
    
    results = []
    for name, payload in payloads:
        info(f"尝试 [{name}]...")
        try:
            start = datetime.now()
            resp = await client.post(url, json=payload, headers=headers, timeout=15.0)
            latency = (datetime.now() - start).total_seconds() * 1000
            data = resp.json()
            
            info(f"状态码: {resp.status_code} | 延迟: {latency:.0f}ms")
            
            if resp.status_code == 200:
                is_real, reason = is_real_data(data)
                if is_real:
                    ok(f"[{name}] 获取到真实案例数据! | {reason}")
                    body = data.get("body") or data.get("data")
                    if isinstance(body, dict):
                        items = body.get("data") or body.get("list") or []
                        if items:
                            first = items[0]
                            preview = {k: str(v)[:60] for k, v in list(first.items())[:8]}
                            info(f"  首条数据预览: {json.dumps(preview, ensure_ascii=False)}")
                    
                    results.append({"format": name, "success": True, "real_data": True, "data": data})
                    break
                else:
                    warn(f"[{name}] 未获取到真实数据: {reason}")
                    results.append({"format": name, "success": True, "real_data": False, "reason": reason})
            else:
                warn(f"[{name}] HTTP {resp.status_code}: {str(resp.text)[:200]}")
                
        except Exception as e:
            fail(f"[{name}] 异常: {type(e).__name__}: {e}")
            results.append({"format": name, "success": False, "error": str(e)})
    
    return {"results": results}


async def test_backend_law_via_proxy(client: httpx.AsyncClient) -> dict[str, Any]:
    """通过后端代理测试法规检索"""
    log("4. 法规检索 (通过后端 /api/v1/deli/law)", C)
    
    try:
        resp = await client.post(
            f"{BACKEND_URL}/api/v1/deli/law",
            json={"keywords": TEST_KEYWORDS_LAW, "page_no": 1, "page_size": 3},
            timeout=30.0
        )
        data = resp.json()
        
        if resp.status_code == 200:
            is_real, reason = is_real_data(data)
            if is_real:
                ok(f"后端代理成功! | {reason}")
            else:
                warn(f"后端返回但非真实数据: {reason}")
            info(f"完整响应: {json.dumps(data, ensure_ascii=False)[:500]}")
            return {"success": True, "real_data": is_real, "reason": reason, "data": data}
        else:
            fail(f"HTTP {resp.status_code}: {resp.text[:200]}")
            return {"success": False, "status": resp.status_code}
    except Exception as e:
        fail(f"异常: {e}")
        return {"success": False, "error": str(e)}


async def test_backend_case_via_proxy(client: httpx.AsyncClient) -> dict[str, Any]:
    """通过后端代理测试案例检索"""
    log("5. 案例检索 (通过后端 /api/v1/deli/case)", C)
    
    try:
        resp = await client.post(
            f"{BACKEND_URL}/api/v1/deli/case",
            json={"keywords": TEST_KEYWORDS_CASE, "page_no": 1, "page_size": 3},
            timeout=30.0
        )
        data = resp.json()
        
        if resp.status_code == 200:
            is_real, reason = is_real_data(data)
            if is_real:
                ok(f"后端代理成功! | {reason}")
            else:
                warn(f"后端返回但非真实数据: {reason}")
            info(f"完整响应: {json.dumps(data, ensure_ascii=False)[:500]}")
            return {"success": True, "real_data": is_real, "reason": reason, "data": data}
        else:
            fail(f"HTTP {resp.status_code}: {resp.text[:200]}")
            return {"success": False, "status": resp.status_code}
    except Exception as e:
        fail(f"异常: {e}")
        return {"success": False, "error": str(e)}


async def main():
    print(f"\n{BOLD}{M}╔══════════════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{M}║     LegalAI API 连通性 & 数据真实性 测试工具       ║{RESET}")
    print(f"{BOLD}{M}║         {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                  ║{RESET}")
    print(f"{BOLD}{M}╚══════════════════════════════════════════════════╝{RESET}")
    
    async with httpx.AsyncClient() as client:
        # 1. 健康检查
        health = await test_backend_health(client)
        
        # 2-3. 直连得理API
        law_direct = await test_deli_law_direct(client)
        case_direct = await test_deli_case_direct(client)
        
        # 4-5. 通过后端代理（仅在后端在线时）
        if health["status"] == "healthy":
            law_proxy = await test_backend_law_via_proxy(client)
            case_proxy = await test_backend_case_via_proxy(client)
        else:
            warn("后端不在线，跳过代理测试")
            law_proxy = case_proxy = None
    
    # ==================== 汇总报告 ====================
    print(f"\n{BOLD}{M}{'='*60}{RESET}")
    print(f"{BOLD}{M}  📊 测试结果汇总报告{RESET}")
    print(f"{BOLD}{M}{'='*60}{RESET}\n")
    
    # 后端状态
    status_icon = G + "[ONLINE]" + RESET if health["status"] == "healthy" else R + "[OFFLINE]" + RESET
    print(f"  后端服务:       {status_icon} ({health['status']})")
    if health.get("latency_ms"):
        print(f"  后端延迟:       {health['latency_ms']}ms")
    
    # 法规API
    law_ok = any(r.get("real_data") for r in law_direct.get("results", []))
    law_icon = G + "[REAL DATA]" + RESET if law_ok else Y + "[MOCK/FALLBACK]" + RESET
    print(f"  法规API(直连):  {law_icon} 成功格式: ", end="")
    ok_formats = [r["format"] for r in law_direct.get("results", []) if r.get("real_data")]
    print(", ".join(ok_formats) if ok_formats else "-")
    
    # 案例API
    case_ok = any(r.get("real_data") for r in case_direct.get("results", []))
    case_icon = G + "[REAL DATA]" + RESET if case_ok else Y + "[MOCK/FALLBACK]" + RESET
    print(f"  案例API(直连):  {case_icon} 成功格式: ", end="")
    ok_formats = [r["format"] for r in case_direct.get("results", []) if r.get("real_data")]
    print(", ".join(ok_formats) if ok_formats else "-")
    
    # 代理结果
    if health["status"] == "healthy":
        proxy_law_ok = law_proxy.get("real_data") if law_proxy else False
        proxy_case_ok = case_proxy.get("real_data") if case_proxy else False
        print(f"  法规API(代理):  {(G+'[REAL]'+RESET) if proxy_law_ok else (Y+'[MOCK]'+RESET)}")
        print(f"  案例API(代理):  {(G+'[REAL]'+RESET) if proxy_case_ok else (Y+'[MOCK]'+RESET)}")
    
    print()
    
    # 结论
    all_real = law_ok and case_ok
    if all_real:
        print(f"  {G}{BOLD}[结论] 得理法律API连接正常，返回真实数据！{RESET}")
    elif law_ok or case_ok:
        partial = "法规" if law_ok else "案例"
        print(f"  {Y}{BOLD}[结论] 部分API正常({partial})，另一项可能需要检查参数或凭证{RESET}")
    else:
        print(f"  {R}{BOLD}[结论] 所有API均未返回真实数据，可能原因：{RESET}")
        print(f"  {R}  1. API凭证(AppID/Secret)无效或过期{RESET}")
        print(f"  {R}  2. 网络问题（需确认能否访问 openapi.delilegal.com）{RESET}")
        print(f"  {R}  3. API 参数格式变更（查看官方文档）{RESET}")
        print(f"  {R}  4. API 配额用尽{RESET}")
    
    print()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Y}测试被用户中断{RESET}")
    except Exception as e:
        print(f"\n{R}测试脚本异常: {type(e).__name__}: {e}{RESET}")
        sys.exit(1)

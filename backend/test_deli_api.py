import httpx
import asyncio

DELI_LEGAL_BASE_URL = "https://openapi.delilegal.com"
DELI_LEGAL_APPID = "QthdBErlyaYvyXul"
DELI_LEGAL_SECRET = "EC5D455E6BD348CE8E18BE05926D2EBE"

async def test_law_search():
    """测试法规搜索"""
    print("="*60)
    print("测试法规搜索 API")
    print("="*60)
    
    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/queryListLaw"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }
    
    # 使用最宽泛的关键词
    payload = {
        "pageNo": 1,
        "pageSize": 10,
        "sortField": "correlation",
        "sortOrder": "desc",
        "condition": {
            "keywords": ["民法", "合同", "劳动", "民法典"],
            "fieldName": "semantic"
        }
    }
    
    print(f"\n请求 URL: {url}")
    print(f"请求 Payload: {payload}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            print(f"\n响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n完整响应:")
                print(result)
                
                if result.get("success"):
                    print(f"\n✅ API 调用成功！")
                    if result.get("body", {}).get("data"):
                        count = len(result["body"]["data"])
                        print(f"✅ 找到 {count} 条法规！")
                        for i, item in enumerate(result["body"]["data"][:3]):
                            print(f"\n法规 {i+1}:")
                            print(f"  - 名称: {item.get('lawName') or item.get('title')}")
                            print(f"  - 层级: {item.get('lawLevel') or item.get('levelName')}")
                    else:
                        print(f"⚠️ 未找到法规数据")
                else:
                    print(f"❌ API 返回失败: {result.get('msg')}")
            else:
                print(f"❌ HTTP 请求失败: {response.text}")
                
    except Exception as e:
        print(f"\n❌ 异常: {str(e)}")
        import traceback
        traceback.print_exc()


async def test_case_search():
    """测试案例搜索"""
    print("\n" + "="*60)
    print("测试案例搜索 API")
    print("="*60)
    
    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/queryListCase"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }
    
    payload = {
        "pageNo": 1,
        "pageSize": 10,
        "sortField": "correlation",
        "sortOrder": "desc",
        "condition": {
            "keywordArr": ["合同纠纷", "民事", "劳动争议"]
        }
    }
    
    print(f"\n请求 URL: {url}")
    print(f"请求 Payload: {payload}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            print(f"\n响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n完整响应:")
                print(result)
                
                if result.get("success"):
                    print(f"\n✅ API 调用成功！")
                    if result.get("body", {}).get("data"):
                        count = len(result["body"]["data"])
                        print(f"✅ 找到 {count} 个案例！")
                    else:
                        print(f"⚠️ 未找到案例数据")
                else:
                    print(f"❌ API 返回失败: {result.get('msg')}")
            else:
                print(f"❌ HTTP 请求失败: {response.text}")
                
    except Exception as e:
        print(f"\n❌ 异常: {str(e)}")
        import traceback
        traceback.print_exc()


async def main():
    print("\n" + "="*60)
    print("得理法律 API 测试工具")
    print("="*60)
    
    await test_law_search()
    await test_case_search()
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())

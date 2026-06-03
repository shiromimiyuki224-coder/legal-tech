import httpx
import asyncio
import json

DELI_LEGAL_BASE_URL = "https://openapi.delilegal.com"
DELI_LEGAL_APPID = "QthdBErlyaYvyXul"
DELI_LEGAL_SECRET = "EC5D455E6BD348CE8E18BE05926D2EBE"

async def test_law_search():
    """测试法规搜索"""
    print("开始测试法规搜索...")
    
    url = f"{DELI_LEGAL_BASE_URL}/api/qa/v3/search/queryListLaw"
    headers = {
        "appid": DELI_LEGAL_APPID,
        "secret": DELI_LEGAL_SECRET,
        "Content-Type": "application/json"
    }
    
    payload = {
        "pageNo": 1,
        "pageSize": 5,
        "sortField": "correlation",
        "sortOrder": "desc",
        "condition": {
            "keywords": ["民法"],
            "fieldName": "semantic"
        }
    }
    
    print(f"请求: {url}")
    print(f"关键词: {payload['condition']['keywords']}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            print(f"状态码: {response.status_code}")
            
            result = response.json()
            
            with open('test_result.json', 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            print("\n结果已保存到 test_result.json")
            
            if result.get("success"):
                print("\n✅ API调用成功!")
                data = result.get("body", {}).get("data", [])
                print(f"找到 {len(data)} 条法规")
                
                for i, item in enumerate(data):
                    print(f"\n{i+1}. {item.get('lawName') or item.get('title')}")
            else:
                print(f"\n❌ API返回失败: {result.get('msg')}")
                
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_law_search())

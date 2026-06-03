import httpx
import asyncio
import json

BASE_URL = "http://127.0.0.1:8002"

async def test_case_api():
    """测试查询案例API"""
    print("=" * 60)
    print("Test 1: Search Legal Cases API")
    print("=" * 60)
    
    url = f"{BASE_URL}/api/v1/deli/case"
    payload = {
        "keywords": ["上班途中车祸工伤案例"],
        "page_no": 1,
        "page_size": 3
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("\nOK: Query successful!")
                print("\nFull response:")
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"Error: Request failed - {response.text}")
                
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\n")

async def test_law_api():
    """测试查询法规API"""
    print("=" * 60)
    print("Test 2: Search Laws API")
    print("=" * 60)
    
    url = f"{BASE_URL}/api/v1/deli/law"
    payload = {
        "keywords": ["深圳市房地产相关的法律规定有哪些？"],
        "page_no": 1,
        "page_size": 3
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("\nOK: Query successful!")
                print("\nFull response:")
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"Error: Request failed - {response.text}")
                
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\n")

async def main():
    print("\n")
    print("=" * 60)
    print("Deli Legal API Test Tool")
    print("=" * 60)
    print("\n")
    
    await test_case_api()
    await test_law_api()
    
    print("=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())

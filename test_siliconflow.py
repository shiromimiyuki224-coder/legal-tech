import httpx, asyncio, json

async def test():
    api_key = 'sk-tntojqgcikmgnsffblkxfcbjbslfwyujoygqrprqkbmoisdn'
    url = 'https://api.siliconflow.cn/v1/chat/completions'
    headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}
    payload = {
        'model': 'Pro/zai-org/GLM-4.7',
        'messages': [{'role': 'user', 'content': '回复OK'}],
        'max_tokens': 50,
        'temperature': 0.1
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload, headers=headers)
            print(f'状态码: {resp.status_code}')
            if resp.status_code == 200:
                data = resp.json()
                content = data['choices'][0]['message']['content']
                print(f'成功! 返回: {content[:200]}')
                print(f'模型: {data.get("model")}')
                print(f'Token用量: {json.dumps(data.get("usage"), ensure_ascii=False)}')
            else:
                print(f'失败: {resp.text[:500]}')
    except Exception as e:
        print(f'异常: {type(e).__name__}: {e}')

asyncio.run(test())

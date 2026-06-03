from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/playbooks", tags=["Playbook规则"])


@router.get("/")
async def list_playbooks(category: str = None, page: int = 1, size: int = 10):
    """
    获取 Playbook 规则列表
    """
    # TODO: 从数据库查询
    playbooks = [
        {
            "id": "pb1",
            "title": "通用软件外包审查",
            "author": "LegalAI 官方团队",
            "description": "包含源码归属、数据安全、交付验收等 120 个核心检查点。",
            "downloads": 12000,
            "price": 0,
            "pro": False,
            "category": "软件开发"
        },
        {
            "id": "pb2",
            "title": "高科技企业数据合规",
            "author": "某红圈所资深合伙人",
            "description": "深度贴合《个保法》《数据安全法》，含跨境数据流转审查。",
            "downloads": 3400,
            "price": 4999,
            "pro": True,
            "category": "数据合规"
        }
    ]
    
    if category:
        playbooks = [pb for pb in playbooks if pb.get("category") == category]
    
    return {
        "items": playbooks,
        "total": len(playbooks),
        "page": page,
        "size": size
    }


@router.get("/{playbook_id}")
async def get_playbook(playbook_id: str):
    """
    获取 Playbook 详情
    """
    return {
        "id": playbook_id,
        "title": "通用软件外包审查",
        "rules": [
            {"id": "r1", "name": "源码归属", "check_points": ["自主研发代码归属", "外包代码归属", "开源代码使用"]},
            {"id": "r2", "name": "数据安全", "check_points": ["数据存储要求", "数据访问权限", "数据泄露责任"]}
        ]
    }

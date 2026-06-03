from fastapi import APIRouter
from app.schemas.document import ESignRequest

router = APIRouter(prefix="/api/v1/integration", tags=["第三方集成"])


@router.post("/esign")
async def trigger_e_signature(request: ESignRequest):
    """
    触发电子签名
    
    【集成第三方API】：
    当内部审批通过后，调用法大大或e签宝的 Open API 发起电子签名流程
    """
    # TODO: 调用法大大 API
    # result = await fafafa.send_sign_request(doc_id)
    
    # TODO: 或调用 e签宝 API
    # result = await esign.send_sign_request(doc_id)
    
    return {
        "status": "success",
        "message": f"已将文档 {request.doc_id} 推送至 {request.provider} 发起签署。",
        "sign_url": "https://example.com/sign/xxx"  # 签名链接
    }


@router.get("/esign/{sign_id}/status")
async def get_sign_status(sign_id: str):
    """
    查询签名状态
    """
    # TODO: 调用第三方 API 查询状态
    return {
        "sign_id": sign_id,
        "status": "pending",  # pending, signed, rejected, expired
        "signers": [
            {"name": "甲方", "status": "signed"},
            {"name": "乙方", "status": "pending"}
        ]
    }

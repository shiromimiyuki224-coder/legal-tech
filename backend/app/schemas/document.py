from pydantic import BaseModel
from typing import List, Optional


class RiskItem(BaseModel):
    """风险项"""
    id: str
    risk_name: str
    risk_level: str  # 高, 中, 低
    original_text: str
    redline_suggestion: str
    playbook_reference: str


class ReviewResponse(BaseModel):
    """审查响应"""
    doc_id: str
    score: int
    risks: List[RiskItem]
    summary: str


class ChatRequest(BaseModel):
    """对话请求"""
    doc_id: Optional[str] = None
    question: str
    message: Optional[str] = None


class ChatResponse(BaseModel):
    """对话响应"""
    reply: str
    source_quotes: Optional[List[str]] = None


class DocumentUploadResponse(BaseModel):
    """文件上传响应"""
    doc_id: str
    filename: str
    status: str
    message: Optional[str] = None
    text_length: Optional[int] = None
    review: Optional[dict] = None
    data_source: Optional[str] = None


class ESignRequest(BaseModel):
    """电子签名请求"""
    doc_id: str
    provider: str = "法大大"


class DeliSearchRequest(BaseModel):
    """得理法律搜索请求"""
    keywords: list
    page_no: int = 1
    page_size: int = 5


class ContractSchema(BaseModel):
    """合同记录（contracts 表）"""
    id: str
    filename: str
    file_size: Optional[int] = None
    risk_score: Optional[int] = None
    risk_level: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[str] = None


class ContractListResponse(BaseModel):
    """合同列表响应"""
    contracts: List[ContractSchema]

"""
LegalAI Backend - 智能合规审查平台后端服务
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

# 创建应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="智能合规审查平台后端服务 - 基于 FastAPI + Python"
)

# 配置跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应配置具体域名列表
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
from app.api import document, chat, integration, playbook, export, auth

app.include_router(document.router)
app.include_router(chat.router)
app.include_router(integration.router)
app.include_router(playbook.router)
app.include_router(export.router)
app.include_router(auth.router)


@app.get("/")
def read_root():
    return {
        "message": "LegalAI Backend Service is running",
        "version": settings.VERSION,
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

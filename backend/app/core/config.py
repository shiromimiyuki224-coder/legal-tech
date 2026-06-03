from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

# 确保环境变量加载：先手动加载 backend/.env，BaseSettings 也会自动读
_ENV_FILE = Path(__file__).parent.parent.parent / ".env"  # backend/.env
if _ENV_FILE.exists():
    with open(_ENV_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, val = line.partition("=")
                val = val.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = val


class Settings(BaseSettings):
    """应用配置"""
    APP_NAME: str = "LegalAI Backend"
    VERSION: str = "1.0.0"
    DEBUG: bool = True

    # API Keys - Gemini (预留)
    GEMINI_API_KEY: Optional[str] = None
    TENCENT_SECRET_ID: Optional[str] = None
    TENCENT_SECRET_KEY: Optional[str] = None

    # ==================== SiliconFlow LLM 配置 ====================
    SILICONFLOW_API_KEY: Optional[str] = None
    SILICONFLOW_BASE_URL: Optional[str] = "https://api.siliconflow.cn/v1"
    SILICONFLOW_MODEL: Optional[str] = "Pro/zai-org/GLM-4.7"

    # 腾讯云 COS
    COS_BUCKET: str = "legalai-documents"
    COS_REGION: str = "ap-guangzhou"

    # 文件上传
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB

    # ==================== Supabase 配置 ====================
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_KEY: str = ""

    # JWT 配置
    JWT_SECRET: str = "legalai-jwt-secret-key-2026"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

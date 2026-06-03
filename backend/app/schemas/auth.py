"""认证相关 Pydantic 模型"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class LoginRequest(BaseModel):
    """登录请求"""
    email: str = Field(..., description="邮箱")
    password: str = Field(..., min_length=6, description="密码")


class RegisterRequest(BaseModel):
    """注册请求"""
    email: str = Field(..., description="邮箱")
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")


class UserResponse(BaseModel):
    """用户信息响应"""
    id: str
    email: str
    username: str
    role: str
    is_active: bool
    created_at: Optional[datetime] = None


class AuthResponse(BaseModel):
    """登录/注册响应"""
    success: bool
    message: str
    token: Optional[str] = None
    user: Optional[UserResponse] = None

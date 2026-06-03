"""认证 API - 登录、注册、获取用户信息"""
import bcrypt
import jwt
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import settings
from app.core.supabase import get_supabase
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    UserResponse,
    AuthResponse,
)

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])
security = HTTPBearer()


# ==================== 工具函数 ====================

def hash_password(password: str) -> str:
    """对密码进行哈希"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    """验证密码"""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def create_token(user_id: str, email: str) -> str:
    """生成 JWT token"""
    payload = {
        "sub": user_id,
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRE_HOURS),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """解码 JWT token"""
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token 已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="无效的 Token")


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """获取当前登录用户（依赖注入）"""
    payload = decode_token(credentials.credentials)
    supabase = get_supabase()

    result = supabase.table("users").select("*").eq("id", payload["sub"]).execute()
    if not result.data:
        raise HTTPException(status_code=401, detail="用户不存在")

    user = result.data[0]
    if not user.get("is_active"):
        raise HTTPException(status_code=403, detail="账户已被禁用")

    return user


# ==================== API 端点 ====================

@router.post("/login", response_model=AuthResponse)
def login(req: LoginRequest):
    """用户登录"""
    supabase = get_supabase()

    # 查找用户
    result = supabase.table("users").select("*").eq("email", req.email).execute()
    if not result.data:
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    user = result.data[0]

    # 验证密码
    if not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    # 检查账户状态
    if not user.get("is_active"):
        raise HTTPException(status_code=403, detail="账户已被禁用，请联系管理员")

    # 生成 token
    token = create_token(user["id"], user["email"])

    # 更新最后登录时间
    supabase.table("users").update({"updated_at": "now()"}).eq("id", user["id"]).execute()

    return AuthResponse(
        success=True,
        message="登录成功",
        token=token,
        user=UserResponse(
            id=user["id"],
            email=user["email"],
            username=user["username"],
            role=user["role"],
            is_active=user["is_active"],
            created_at=user.get("created_at"),
        ),
    )


@router.post("/register", response_model=AuthResponse)
def register(req: RegisterRequest):
    """用户注册"""
    supabase = get_supabase()

    # 检查邮箱是否已注册
    existing = supabase.table("users").select("id").eq("email", req.email).execute()
    if existing.data:
        raise HTTPException(status_code=409, detail="该邮箱已被注册")

    # 检查用户名是否已存在
    existing_username = supabase.table("users").select("id").eq("username", req.username).execute()
    if existing_username.data:
        raise HTTPException(status_code=409, detail="该用户名已被使用")

    # 创建用户
    password_hash = hash_password(req.password)
    result = supabase.table("users").insert({
        "email": req.email,
        "username": req.username,
        "password_hash": password_hash,
        "role": "user",
        "is_active": True,
    }).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="注册失败，请稍后重试")

    user = result.data[0]
    token = create_token(user["id"], user["email"])

    return AuthResponse(
        success=True,
        message="注册成功",
        token=token,
        user=UserResponse(
            id=user["id"],
            email=user["email"],
            username=user["username"],
            role=user["role"],
            is_active=user["is_active"],
            created_at=user.get("created_at"),
        ),
    )


@router.get("/me", response_model=UserResponse)
def get_me(user: dict = Depends(get_current_user)):
    """获取当前登录用户信息"""
    return UserResponse(
        id=user["id"],
        email=user["email"],
        username=user["username"],
        role=user["role"],
        is_active=user["is_active"],
        created_at=user.get("created_at"),
    )

"""Supabase 客户端单例"""
from supabase import create_client, Client
from app.core.config import settings

_supabase: Client | None = None
_supabase_service: Client | None = None


def get_supabase() -> Client:
    """获取 Supabase 客户端实例（匿名密钥，用于查询和认证）"""
    global _supabase
    if _supabase is None:
        _supabase = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_ANON_KEY
        )
    return _supabase


def get_supabase_service() -> Client:
    """获取 Supabase 服务端客户端（service_role 密钥，可绕过 RLS 进行写操作）"""
    global _supabase_service
    if _supabase_service is None:
        _supabase_service = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_KEY
        )
    return _supabase_service

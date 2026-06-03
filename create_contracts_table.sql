-- 在 Supabase SQL Editor 中执行此文件
-- 打开 https://supabase.com/dashboard/project/evtxuiwrljcseujwtwmp/sql
-- 粘贴以下内容并执行

-- 创建 contracts 表
CREATE TABLE IF NOT EXISTS public.contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    content_path TEXT,
    risk_score INTEGER,
    risk_level TEXT DEFAULT '未知',
    status TEXT DEFAULT 'uploaded',
    review_result JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 启用行级安全策略
ALTER TABLE public.contracts ENABLE ROW LEVEL SECURITY;

-- 用户只能查看自己的合同
CREATE POLICY "Users can view own contracts"
    ON public.contracts FOR SELECT
    USING (auth.uid() = user_id);

-- 用户只能插入自己的合同
CREATE POLICY "Users can insert own contracts"
    ON public.contracts FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- 用户只能更新自己的合同
CREATE POLICY "Users can update own contracts"
    ON public.contracts FOR UPDATE
    USING (auth.uid() = user_id);

-- 用户只能删除自己的合同
CREATE POLICY "Users can delete own contracts"
    ON public.contracts FOR DELETE
    USING (auth.uid() = user_id);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_contracts_user_id ON public.contracts(user_id);
CREATE INDEX IF NOT EXISTS idx_contracts_created_at ON public.contracts(created_at DESC);

-- 允许认证用户访问
GRANT ALL ON public.contracts TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO authenticated;

-- 验证
SELECT 'contracts table created successfully' AS result;
SELECT count(*) FROM information_schema.tables WHERE table_name = 'contracts';

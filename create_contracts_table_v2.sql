-- 在 Supabase SQL Editor 中执行
-- 打开 https://supabase.com/dashboard/project/evtxuiwrljcseujwtwmp/sql
-- 粘贴以下内容并执行（已处理重复创建问题）

-- 1. 创建 contracts 表（IF NOT EXISTS）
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

-- 2. 启用行级安全
ALTER TABLE public.contracts ENABLE ROW LEVEL SECURITY;

-- 3. 删除旧策略（如果存在）再重建
DROP POLICY IF EXISTS "Users can view own contracts" ON public.contracts;
DROP POLICY IF EXISTS "Users can insert own contracts" ON public.contracts;
DROP POLICY IF EXISTS "Users can update own contracts" ON public.contracts;
DROP POLICY IF EXISTS "Users can delete own contracts" ON public.contracts;

-- 4. 重建策略
CREATE POLICY "Users can view own contracts"
    ON public.contracts FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own contracts"
    ON public.contracts FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own contracts"
    ON public.contracts FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own contracts"
    ON public.contracts FOR DELETE
    USING (auth.uid() = user_id);

-- 5. 索引（IF NOT EXISTS）
CREATE INDEX IF NOT EXISTS idx_contracts_user_id ON public.contracts(user_id);
CREATE INDEX IF NOT EXISTS idx_contracts_created_at ON public.contracts(created_at DESC);

-- 6. 权限
GRANT ALL ON public.contracts TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO authenticated;

-- 7. 验证
SELECT 'contracts table ready' AS result;
SELECT count(*) AS table_count FROM information_schema.tables 
WHERE table_schema = 'public' AND table_name = 'contracts';

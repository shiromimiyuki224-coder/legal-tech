---
name: legalai-three-features
overview: 实现三个功能：1) 真实文件扫描解析（替换 ChatView 中的 mock 数据）；2) 用户头像下拉菜单 + 个人主页；3) 后端 contracts 表 + 前端合同记录关联用户
design:
  architecture:
    component: shadcn
  styleKeywords:
    - Glassmorphism
    - 蓝紫渐变
    - 毛玻璃
    - 科技感
    - 暗色主题
    - 发光效果
    - 微动画
  fontSystem:
    fontFamily: PingFang SC
    heading:
      size: 24px
      weight: 700
    subheading:
      size: 16px
      weight: 500
    body:
      size: 14px
      weight: 400
  colorSystem:
    primary:
      - "#06b6d4"
      - "#3b82f6"
      - "#8b5cf6"
    background:
      - "#0f172a"
      - "#1e293b"
      - "#1e293bcc"
    text:
      - "#f8fafc"
      - "#94a3b8"
      - "#06b6d4"
    functional:
      - "#10b981"
      - "#f59e0b"
      - "#ef4444"
      - "#6366f1"
todos:
  - id: create-contracts-table
    content: 在 Supabase 中执行 SQL 创建 contracts 表（含 user_id 外键、filename、file_path、risk_score、created_at 等字段）
    status: completed
  - id: update-document-upload
    content: 修改 backend/app/api/document.py 上传接口，上传成功后向 contracts 表插入记录（带 user_id）
    status: completed
    dependencies:
      - create-contracts-table
  - id: add-document-list-api
    content: 在 document.py 中新增 GET /api/v1/document/list 接口，返回当前用户的合同列表
    status: completed
    dependencies:
      - create-contracts-table
  - id: update-schemas
    content: 在 backend/app/schemas/document.py 中新增 ContractSchema 和 ContractListResponse 模型
    status: completed
    dependencies:
      - add-document-list-api
  - id: update-chatview-api
    content: 修改 frontend/src/views/ChatView.vue，将 mock 数据替换为调用真实 API 获取合同列表和内容
    status: completed
    dependencies:
      - add-document-list-api
  - id: add-api-methods
    content: 在 frontend/src/lib/api.js 中新增 fetchContracts() 和 getContractContent() 方法
    status: completed
    dependencies:
      - add-document-list-api
  - id: create-profile-view
    content: 创建 frontend/src/views/ProfileView.vue 个人主页视图（用户信息卡片 + 合同列表 + 统计区块）
    status: completed
  - id: update-sidebar-dropdown
    content: 修改 frontend/src/components/Sidebar.vue，将头像区域改为点击弹出下拉菜单（个人主页 + 退出登录）
    status: completed
    dependencies:
      - create-profile-view
  - id: update-app-vue
    content: 修改 frontend/src/App.vue，注册 ProfileView 组件并支持 profile 视图切换
    status: completed
    dependencies:
      - create-profile-view
---

## 用户需求

### 需求1：真实文件扫描

当前 ChatView 中的合同列表（`contracts.value`）和合同内容（`contractContent`）均为硬编码的 mock 数据，用户上传文件后无法在聊天页面看到真实文件并进行问答。需要将 ChatView 改为从后端获取用户真实上传的合同列表和解析内容。

### 需求2：用户头像下拉菜单 + 个人主页

当前 Sidebar 底部头像区域（第46-51行）点击无反应，只有退出按钮。需要：

- 点击头像弹出下拉菜单，包含"个人主页"和"退出登录"选项
- 新增个人主页视图（ProfileView），展示用户信息和其上传的合同记录，风格与整体蓝紫 glass 风格协调

### 需求3：合同记录表（真实数据持久化）

当前用户上传的合同文件仅保存在本地 `uploads/` 目录，未存入数据库，无法按用户查询历史记录。需要在 Supabase PostgreSQL 中新建 `contracts` 表，记录每份合同的所属用户、文件名、存储路径、上传时间、风险评分等信息，并实现前后端关联。

## 技术栈

- 前端：Vue 3（Composition API）+ Vite + TailwindCSS（现有栈，无变更）
- 后端：FastAPI + Supabase Python Client（现有栈，无变更）
- 数据库：Supabase PostgreSQL

## 实现方案

### 需求1：真实文件扫描

**策略**：将 ChatView 的 mock 数据替换为真实 API 调用。

**关键修改**：

1. 后端新增 `GET /api/v1/document/list` 接口，返回当前用户的所有合同列表（从 `contracts` 表查询）
2. 后端新增 `GET /api/v1/document/{doc_id}/content` 接口（已有，需确保返回正确格式）
3. 前端 ChatView.vue `contracts.value` 改为 `onMounted` 时调用列表接口
4. 前端 ChatView.vue `contractContent` 改为根据 `selectedContract` 动态调用内容接口

**数据流**：

```
用户登录 → ChatView 挂载 → 调用 GET /api/v1/document/list → 填充 contracts.value
选择合同 → 调用 GET /api/v1/document/{doc_id}/content → 填充 contractContent
```

### 需求2：用户头像下拉菜单 + 个人主页

**策略**：在 Sidebar 头像区域添加点击下拉菜单，新增 ProfileView.vue。

**关键修改**：

1. `Sidebar.vue` 第46行：将静态头像区域改为可点击，点击后显示绝对定位的下拉菜单（glass 风格）
2. 下拉菜单选项：

- 👤 个人主页（导航到 `profile`）
- 🚪 退出登录（触发 `logout` 事件）

3. 新建 `frontend/src/views/ProfileView.vue`：

- 用户信息卡片（头像、用户名、邮箱、注册时间）
- 我的合同列表（从 contracts 表查询，点击可查看/下载）
- 合同统计（总数、风险分布）

4. `App.vue`：新增 `profile` 作为 currentView 的可选值，注册 ProfileView 组件

**下拉菜单实现要点**：

- 使用 `ref(false)` 控制菜单显示/隐藏
- 点击外部关闭：用 `@click.away` 或 `document.addEventListener('click', ...)`
- 菜单用绝对定位在头像上方弹出

### 需求3：合同记录表

**策略**：在 Supabase PostgreSQL 中创建 `contracts` 表，修改上传接口写入记录。

**数据库表设计**：

```sql
CREATE TABLE contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) NOT NULL,
    filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    content_path TEXT,
    risk_score INTEGER,
    status TEXT DEFAULT 'uploaded',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

**关键修改**：

1. 后端：修改 `document.py` 的 `/upload` 接口，上传成功后往 `contracts` 表插入记录（带 `user_id`）
2. 后端：新增 `GET /api/v1/document/list` 接口，用 `get_current_user` 依赖获取当前用户，查询其合同列表
3. 后端：`get_current_user` 依赖已存在（`auth.py` 第55行），直接复用
4. 前端：`lib/api.js` 新增 `fetchContracts()` 方法，调用列表接口

**实现注意事项**：

- Supabase 操作使用 `supabase.table("contracts").insert(...)` 和 `.select().eq("user_id", user_id)`
- `user_id` 从 JWT token 解码得到（`get_current_user` 依赖已处理）
- 需要先在 Supabase SQL Editor 中执行建表 SQL

## 架构设计

### 系统架构图

```mermaid
flowchart TB
    subgraph 前端
        A[Sidebar.vue<br/>头像下拉菜单] --> B[ProfileView.vue<br/>个人主页]
        C[ChatView.vue<br/>聊天视图] --> D[API: /document/list]
        C --> E[API: /document/content]
        F[ReviewView.vue<br/>审查视图] --> G[API: /document/upload]
    end

    subgraph 后端
        D --> H[document.py<br/>list接口]
        E --> I[document.py<br/>content接口]
        G --> J[document.py<br/>upload接口]
        H --> K[(contracts表)]
        J --> K
        J --> L[(users表)]
    end

    subgraph 数据库 Supabase
        K --> M[contracts]
        L --> N[users]
    end
```

### 数据流

**合同上传流程**：

```
ReviewView 上传文件 → POST /document/upload → 保存文件 + 解析文本 → 写入 contracts 表 → 返回 doc_id
```

**合同列表流程**：

```
ChatView 挂载 → GET /document/list（带 JWT）→ 查询 contracts 表（WHERE user_id=当前用户）→ 返回合同列表
```

**合同内容获取流程**：

```
ChatView 选择合同 → GET /document/{doc_id}/content → 读取 uploads/{doc_id}.txt → 返回文本内容
```

## 目录结构

```
## 目录结构说明
本次修改涉及以下文件：

frontend/src/
├── views/
│   ├── ProfileView.vue          [NEW] 个人主页视图
│   └── ChatView.vue             [MODIFY] 替换 mock 数据为真实 API 调用
├── components/
│   └── Sidebar.vue              [MODIFY] 头像区域改为下拉菜单
├── App.vue                      [MODIFY] 注册 ProfileView，新增 profile 视图
└── lib/
    └── api.js                   [MODIFY] 新增 fetchContracts/getContractContent 方法

backend/app/
├── api/
│   └── document.py              [MODIFY] 上传接口写入 contracts 表；新增 list 接口
├── schemas/
│   └── document.py              [MODIFY] 新增 ContractSchema 和 ContractListResponse
└── (无需新增文件，复用现有 auth.py 的 get_current_user 依赖)
```

## 设计风格

整体采用与现有系统一致的**科技蓝紫色调 + Glass 毛玻璃风格**。

### 个人主页（ProfileView）设计

**页面布局（从上到下）**：

1. **顶部用户信息卡片（Hero Block）**

- 大尺寸头像（96x96），使用 `ui-avatars.com` 动态生成，带蓝紫渐变边框和阴影发光效果
- 用户名（大号字体，白色，text-glow 效果）
- 邮箱（小号，cyan-400 色）
- 注册时间（灰色小字）
- 右侧显示统计数字（合同总数、风险合同数），用玻璃卡片包裹

2. **合同列表区块（My Contracts Block）**

- 标题栏："我的合同" + 上传新合同按钮（cyan 渐变按钮）
- 卡片网格布局，每张合同卡片包含：
    - 文件图标（根据类型显示 PDF/DOCX/TXT 图标）
    - 文件名（白色，截断显示）
    - 上传时间（灰色小字）
    - 风险评分（用颜色标签：绿色=低风险，橙色=中风险，红色=高风险）
    -  hover 效果：卡片轻微放大 + 边框发亮

3. **数据统计区块（Statistics Block）**

- 横向排列的玻璃卡片
- 每张卡片显示一个统计项：总上传数、本月上传、平均风险分、已完成审查数
- 数字用大号字体 + cyan glow 效果

**交互设计**：

- 页面进入时各区块依次淡入（animate-fade-in + slide-up）
- 合同卡片 hover 时有 translateY(-2px) 效果
- 下拉菜单弹出时有 scale + opacity 过渡动画

**响应式**：

- 桌面端：三列卡片网格
- 平板端：两列
- 移动端：单列（当前系统主要面向桌面端，保持桌面优先）

## Agent Extensions

### SubAgent

- **code-explorer**
- 用途：在创建计划阶段已使用，用于探索后端 `document.py` 的完整上传逻辑和 `auth.py` 的用户认证流程，确保方案准确性。
- 预期结果：已获取完整的代码上下文，方案中的文件路径和函数签名均已验证。
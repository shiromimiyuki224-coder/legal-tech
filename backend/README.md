# LegalAI Backend

智能合规审查平台后端服务，基于 FastAPI (Python)

## 技术栈

- **框架**: FastAPI
- **数据库**: 腾讯云 TDSQL / MongoDB (待接入)
- **向量数据库**: 腾讯云 VectorDB (待接入)
- **对象存储**: 腾讯云 COS (待接入)
- **大模型**: 腾讯混元 / DeepSeek / Gemini (待接入)

## 快速开始

### 1. 创建虚拟环境

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量 (可选)

创建 `.env` 文件：

```env
GEMINI_API_KEY=your_api_key
TENCENT_SECRET_ID=your_secret_id
TENCENT_SECRET_KEY=your_secret_key
```

### 4. 启动服务

```bash
python -m uvicorn app.main:app --reload --port 8000
```

或直接运行：

```bash
python app/main.py
```

访问 http://localhost:8000

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 项目结构

```
backend/
├── app/
│   ├── api/            # API 路由
│   │   ├── document.py    # 文档管理
│   │   ├── chat.py        # AI 对话
│   │   ├── integration.py  # 第三方集成
│   │   └── playbook.py    # Playbook 规则
│   ├── core/           # 核心配置
│   │   ├── config.py      # 应用配置
│   │   └── app.py         # 应用工厂
│   ├── schemas/        # Pydantic 模型
│   │   └── document.py
│   ├── services/       # 业务逻辑 (待实现)
│   ├── main.py         # 应用入口
│   └── __init__.py
├── requirements.txt
├── .env.example
└── README.md
```

## API 端点

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/document/upload` | 上传合同文件 |
| GET | `/api/v1/document/{doc_id}/review` | 获取审查结果 |
| POST | `/api/v1/chat` | 合同智能问答 |
| POST | `/api/v1/chat/rewrite` | AI 条款重写 |
| POST | `/api/v1/integration/esign` | 触发电子签名 |
| GET | `/api/v1/playbooks/` | 获取 Playbook 列表 |
| GET | `/api/v1/playbooks/{id}` | 获取 Playbook 详情 |

## 架构说明

### TODO 清单

- [ ] 接入腾讯云 COS 对象存储
- [ ] 接入腾讯云 OCR API (图片/扫描件识别)
- [ ] 接入腾讯云 TDSQL 数据库
- [ ] 接入腾讯云 VectorDB 向量数据库 (RAG)
- [ ] 接入大模型 (腾讯混元 / DeepSeek / Gemini)
- [ ] 消息队列异步处理 (TDMQ)
- [ ] 电子签名集成 (法大大 / e签宝)

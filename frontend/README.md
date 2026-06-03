# LegalAI 前端

智能合规审查平台前端项目，基于 Vue 3 + Vite + Tailwind CSS

## 快速开始

### 安装依赖

```bash
cd frontend
npm install
```

### 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

### 构建生产版本

```bash
npm run build
```

## 项目结构

```
frontend/
├── public/          # 静态资源
├── src/
│   ├── assets/      # CSS 样式
│   ├── components/  # 可复用组件
│   ├── views/       # 页面视图
│   ├── App.vue      # 根组件
│   └── main.js      # 入口文件
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## 功能模块

- **全局仪表盘** - 合同处理数据概览和风险分析
- **智能审查Agent** - 合同上传、AI风险检测、条款重写
- **自然语言审查** - 与合同对话，获取专业建议
- **规则Playbook市场** - 行业级审查规则订阅
- **履约中台监控** - 合同节点跟踪和预警

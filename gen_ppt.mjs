/**
 * LegalAI 新品发布会 PPT 生成脚本
 * 风格：深色科技感 + 金色高光 + 发布会演讲布局
 */
import pptxgen from 'pptxgenjs';

const prs = new pptxgen();
prs.layout = 'LAYOUT_WIDE'; // 16:9

// ── 全局配色 ──────────────────────────────────────────────
const C = {
  bg:      '0A0F1E',   // 深夜蓝黑
  bg2:     '0D1533',   // 卡片背景
  accent1: '00C6FF',   // 青蓝高光
  accent2: 'FFD700',   // 金色
  white:   'FFFFFF',
  gray:    'A0AEC0',
  divider: '1E2A4A',
};

// ── 辅助：渐变背景矩形 ────────────────────────────────────
function addBg(slide) {
  slide.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: '100%', h: '100%',
    fill: { type: 'solid', color: C.bg },
  });
}

// ── 辅助：顶部装饰线 ──────────────────────────────────────
function addTopLine(slide) {
  // 青蓝细线
  slide.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: '100%', h: 0.06,
    fill: { type: 'solid', color: C.accent1 },
    line: { type: 'none' },
  });
  // 金色短线点缀
  slide.addShape(prs.ShapeType.rect, {
    x: 0, y: 0, w: 1.5, h: 0.06,
    fill: { type: 'solid', color: C.accent2 },
    line: { type: 'none' },
  });
}

// ── 辅助：底部角标 ────────────────────────────────────────
function addFooter(slide, num) {
  slide.addText(`LegalAI  ·  智能合规审查平台`, {
    x: 0.4, y: 6.9, w: 8, h: 0.3,
    fontSize: 9, color: C.gray, fontFace: 'Microsoft YaHei',
  });
  if (num) {
    slide.addText(`${num}`, {
      x: 12.1, y: 6.9, w: 0.5, h: 0.3,
      fontSize: 9, color: C.gray, fontFace: 'Microsoft YaHei', align: 'right',
    });
  }
}

// ── 辅助：发光点装饰 ─────────────────────────────────────
function addGlow(slide, x, y, size, color) {
  slide.addShape(prs.ShapeType.ellipse, {
    x, y, w: size, h: size,
    fill: { type: 'solid', color: color || C.accent1 },
    line: { type: 'none' },
    shadow: { type: 'outer', color: color || C.accent1, blur: 24, offset: 0, angle: 0, opacity: 0.6 },
  });
}

// ═══════════════════════════════════════════════════════════
// Slide 1 — 封面
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s);

  // 大光晕背景
  s.addShape(prs.ShapeType.ellipse, {
    x: 3.5, y: 0.8, w: 6, h: 5,
    fill: { type: 'solid', color: '0D2860' },
    line: { type: 'none' },
  });

  // 顶部金色短横线
  s.addShape(prs.ShapeType.rect, {
    x: 4.8, y: 2.2, w: 3, h: 0.05,
    fill: { type: 'solid', color: C.accent2 },
    line: { type: 'none' },
  });

  // 产品名
  s.addText('LegalAI', {
    x: 2.5, y: 2.4, w: 8, h: 1.4,
    fontSize: 72, bold: true, color: C.white,
    fontFace: 'Microsoft YaHei Light', align: 'center',
    glow: { size: 20, opacity: 0.4, color: C.accent1 },
  });

  // 副标题
  s.addText('智能合规审查平台', {
    x: 2.5, y: 3.9, w: 8, h: 0.7,
    fontSize: 26, color: C.accent1, fontFace: 'Microsoft YaHei',
    align: 'center',
  });

  // 金色分隔线
  s.addShape(prs.ShapeType.rect, {
    x: 5.2, y: 4.75, w: 2.3, h: 0.04,
    fill: { type: 'solid', color: C.accent2 },
    line: { type: 'none' },
  });

  // 发布时间
  s.addText('新品发布  ·  2026', {
    x: 2.5, y: 4.9, w: 8, h: 0.4,
    fontSize: 13, color: C.gray, fontFace: 'Microsoft YaHei',
    align: 'center', charSpacing: 4,
  });

  // 技术栈角标
  s.addText('Vue 3  ·  Vite  ·  Tailwind CSS', {
    x: 2.5, y: 6.3, w: 8, h: 0.35,
    fontSize: 10, color: C.gray, fontFace: 'Microsoft YaHei',
    align: 'center',
  });

  addGlow(s, 0.3, 5.5, 0.3, C.accent2);
  addGlow(s, 12.3, 0.8, 0.2, C.accent1);
  addGlow(s, 11.8, 6.2, 0.15, C.accent2);
}

// ═══════════════════════════════════════════════════════════
// Slide 2 — 问题陈述（Why）
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s); addTopLine(s);

  s.addText('当前痛点', {
    x: 0.6, y: 0.45, w: 11.5, h: 0.6,
    fontSize: 11, color: C.accent2, fontFace: 'Microsoft YaHei',
    charSpacing: 5, bold: true,
  });
  s.addText('企业合规审查\n面临的三大挑战', {
    x: 0.6, y: 1.05, w: 11.5, h: 1.5,
    fontSize: 38, bold: true, color: C.white, fontFace: 'Microsoft YaHei Light',
  });

  const problems = [
    { icon: '01', title: '效率低下', desc: '人工审查一份合同耗时数小时，\n遗漏率居高不下' },
    { icon: '02', title: '风险盲区', desc: '复杂条款难以快速识别，\n隐性法律风险难以察觉' },
    { icon: '03', title: '合规滞后', desc: '法规更新频繁，\n企业内部知识库难以实时同步' },
  ];

  problems.forEach((p, i) => {
    const x = 0.6 + i * 4.2;
    // 卡片背景
    s.addShape(prs.ShapeType.roundRect, {
      x, y: 2.8, w: 3.8, h: 3.5, rectRadius: 0.18,
      fill: { type: 'solid', color: C.bg2 },
      line: { color: C.divider, w: 1 },
    });
    // 数字
    s.addText(p.icon, {
      x, y: 3.0, w: 3.8, h: 0.7,
      fontSize: 36, bold: true, color: C.accent1,
      fontFace: 'Arial', align: 'center',
    });
    // 标题
    s.addText(p.title, {
      x, y: 3.75, w: 3.8, h: 0.5,
      fontSize: 20, bold: true, color: C.white,
      fontFace: 'Microsoft YaHei', align: 'center',
    });
    // 描述
    s.addText(p.desc, {
      x: x + 0.2, y: 4.35, w: 3.4, h: 1.6,
      fontSize: 13, color: C.gray,
      fontFace: 'Microsoft YaHei', align: 'center', valign: 'top',
    });
  });

  addFooter(s, 2);
}

// ═══════════════════════════════════════════════════════════
// Slide 3 — 产品定义（What）
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s); addTopLine(s);

  s.addText('产品定义', {
    x: 0.6, y: 0.45, w: 11.5, h: 0.6,
    fontSize: 11, color: C.accent2, fontFace: 'Microsoft YaHei',
    charSpacing: 5, bold: true,
  });
  s.addText('LegalAI 是什么？', {
    x: 0.6, y: 1.05, w: 11.5, h: 0.9,
    fontSize: 38, bold: true, color: C.white, fontFace: 'Microsoft YaHei Light',
  });

  // 左侧大字定义
  s.addShape(prs.ShapeType.rect, {
    x: 0.6, y: 2.2, w: 0.06, h: 3.8,
    fill: { type: 'solid', color: C.accent1 },
    line: { type: 'none' },
  });
  s.addText('一个以 AI 为核心驱动的\n智能合规审查平台\n\n帮助企业法务团队将合同审查\n效率提升 10 倍，风险识别率\n提升至 98%+', {
    x: 0.9, y: 2.2, w: 5.4, h: 4.0,
    fontSize: 18, color: C.white, fontFace: 'Microsoft YaHei',
    valign: 'top', lineSpacingMultiple: 1.6,
  });

  // 右侧三个亮点 pill
  const highlights = [
    { label: 'AI 驱动', sub: '大模型 × 法律专业知识' },
    { label: '全流程覆盖', sub: '审查 · 对话 · 监控 · 规则' },
    { label: '即插即用', sub: 'Vue 3 + Vite 极速部署' },
  ];
  highlights.forEach((h, i) => {
    const y = 2.4 + i * 1.5;
    s.addShape(prs.ShapeType.roundRect, {
      x: 7.0, y, w: 5.6, h: 1.1, rectRadius: 0.55,
      fill: { type: 'solid', color: C.bg2 },
      line: { color: C.accent1, w: 1.5 },
    });
    s.addText(h.label, {
      x: 7.5, y: y + 0.08, w: 4.6, h: 0.45,
      fontSize: 18, bold: true, color: C.white, fontFace: 'Microsoft YaHei',
    });
    s.addText(h.sub, {
      x: 7.5, y: y + 0.55, w: 4.6, h: 0.38,
      fontSize: 12, color: C.accent1, fontFace: 'Microsoft YaHei',
    });
  });

  addFooter(s, 3);
}

// ═══════════════════════════════════════════════════════════
// Slide 4 — 五大功能模块
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s); addTopLine(s);

  s.addText('核心功能', {
    x: 0.6, y: 0.45, w: 11.5, h: 0.6,
    fontSize: 11, color: C.accent2, fontFace: 'Microsoft YaHei',
    charSpacing: 5, bold: true,
  });
  s.addText('五大智能模块，重新定义合规效率', {
    x: 0.6, y: 1.05, w: 11.5, h: 0.9,
    fontSize: 34, bold: true, color: C.white, fontFace: 'Microsoft YaHei Light',
  });

  const modules = [
    { n: '01', name: '全局仪表盘',   desc: '合同处理数据概览\n风险分析可视化' },
    { n: '02', name: '智能审查Agent', desc: '合同上传 · AI风险检测\n条款智能重写' },
    { n: '03', name: '自然语言审查', desc: '与合同对话\n获取专业法律建议' },
    { n: '04', name: '规则Playbook', desc: '行业级审查规则\n订阅与定制' },
    { n: '05', name: '履约中台监控', desc: '合同节点跟踪\n智能预警提醒' },
  ];

  // 第一行 3 个
  modules.slice(0, 3).forEach((m, i) => {
    const x = 0.5 + i * 4.2;
    s.addShape(prs.ShapeType.roundRect, {
      x, y: 2.2, w: 3.9, h: 2.0, rectRadius: 0.14,
      fill: { type: 'solid', color: C.bg2 },
      line: { color: C.divider, w: 1 },
    });
    s.addText(m.n, {
      x: x + 0.2, y: 2.3, w: 0.7, h: 0.55,
      fontSize: 22, bold: true, color: C.accent2, fontFace: 'Arial',
    });
    s.addText(m.name, {
      x: x + 0.2, y: 2.85, w: 3.5, h: 0.45,
      fontSize: 16, bold: true, color: C.white, fontFace: 'Microsoft YaHei',
    });
    s.addText(m.desc, {
      x: x + 0.2, y: 3.35, w: 3.5, h: 0.7,
      fontSize: 11.5, color: C.gray, fontFace: 'Microsoft YaHei',
    });
  });

  // 第二行 2 个（居中）
  modules.slice(3).forEach((m, i) => {
    const x = 2.1 + i * 4.6;
    s.addShape(prs.ShapeType.roundRect, {
      x, y: 4.4, w: 3.9, h: 2.0, rectRadius: 0.14,
      fill: { type: 'solid', color: C.bg2 },
      line: { color: C.divider, w: 1 },
    });
    s.addText(m.n, {
      x: x + 0.2, y: 4.5, w: 0.7, h: 0.55,
      fontSize: 22, bold: true, color: C.accent2, fontFace: 'Arial',
    });
    s.addText(m.name, {
      x: x + 0.2, y: 5.05, w: 3.5, h: 0.45,
      fontSize: 16, bold: true, color: C.white, fontFace: 'Microsoft YaHei',
    });
    s.addText(m.desc, {
      x: x + 0.2, y: 5.55, w: 3.5, h: 0.7,
      fontSize: 11.5, color: C.gray, fontFace: 'Microsoft YaHei',
    });
  });

  addFooter(s, 4);
}

// ═══════════════════════════════════════════════════════════
// Slide 5 — 技术架构
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s); addTopLine(s);

  s.addText('技术架构', {
    x: 0.6, y: 0.45, w: 11.5, h: 0.6,
    fontSize: 11, color: C.accent2, fontFace: 'Microsoft YaHei',
    charSpacing: 5, bold: true,
  });
  s.addText('现代化全栈技术栈，极速启动', {
    x: 0.6, y: 1.05, w: 11.5, h: 0.9,
    fontSize: 34, bold: true, color: C.white, fontFace: 'Microsoft YaHei Light',
  });

  // 前端层
  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 2.2, w: 12.3, h: 0.9, rectRadius: 0.1,
    fill: { type: 'solid', color: '0D2860' },
    line: { color: C.accent1, w: 1.5 },
  });
  s.addText('前端层', {
    x: 0.7, y: 2.3, w: 1.5, h: 0.7,
    fontSize: 13, bold: true, color: C.accent1, fontFace: 'Microsoft YaHei',
  });
  s.addText('Vue 3 组件化   ·   Vite 极速构建   ·   Tailwind CSS 原子化样式   ·   响应式布局', {
    x: 2.3, y: 2.3, w: 10, h: 0.7,
    fontSize: 14, color: C.white, fontFace: 'Microsoft YaHei', valign: 'middle',
  });

  // 业务层
  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 3.3, w: 12.3, h: 0.9, rectRadius: 0.1,
    fill: { type: 'solid', color: '0D2860' },
    line: { color: C.accent2, w: 1.5 },
  });
  s.addText('业务层', {
    x: 0.7, y: 3.4, w: 1.5, h: 0.7,
    fontSize: 13, bold: true, color: C.accent2, fontFace: 'Microsoft YaHei',
  });
  s.addText('仪表盘   ·   AI审查Agent   ·   自然语言对话   ·   Playbook市场   ·   履约监控', {
    x: 2.3, y: 3.4, w: 10, h: 0.7,
    fontSize: 14, color: C.white, fontFace: 'Microsoft YaHei', valign: 'middle',
  });

  // 后端层
  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 4.4, w: 12.3, h: 0.9, rectRadius: 0.1,
    fill: { type: 'solid', color: '0D2860' },
    line: { color: C.gray, w: 1 },
  });
  s.addText('后端层', {
    x: 0.7, y: 4.5, w: 1.5, h: 0.7,
    fontSize: 13, bold: true, color: C.gray, fontFace: 'Microsoft YaHei',
  });
  s.addText('FastAPI   ·   Uvicorn   ·   Python   ·   REST API   ·   AI 模型推理', {
    x: 2.3, y: 4.5, w: 10, h: 0.7,
    fontSize: 14, color: C.white, fontFace: 'Microsoft YaHei', valign: 'middle',
  });

  // 箭头连接线（用矩形模拟）
  [2.1, 3.2, 4.3].forEach((y, i) => {
    if (i < 2) {
      s.addShape(prs.ShapeType.rect, {
        x: 6.4, y: y + 0.9, w: 0.02, h: 0.4,
        fill: { type: 'solid', color: C.divider },
        line: { type: 'none' },
      });
    }
  });

  // 端口信息
  s.addText('开发访问：http://localhost:5173   |   后端：FastAPI + Uvicorn', {
    x: 0.6, y: 5.6, w: 11.5, h: 0.4,
    fontSize: 12, color: C.gray, fontFace: 'Microsoft YaHei', align: 'center',
  });

  addFooter(s, 5);
}

// ═══════════════════════════════════════════════════════════
// Slide 6 — 快速开始（How）
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s); addTopLine(s);

  s.addText('快速上手', {
    x: 0.6, y: 0.45, w: 11.5, h: 0.6,
    fontSize: 11, color: C.accent2, fontFace: 'Microsoft YaHei',
    charSpacing: 5, bold: true,
  });
  s.addText('三步启动，分钟级部署', {
    x: 0.6, y: 1.05, w: 11.5, h: 0.9,
    fontSize: 34, bold: true, color: C.white, fontFace: 'Microsoft YaHei Light',
  });

  const steps = [
    { step: '01', title: '安装依赖', cmd: 'cd frontend\nnpm install' },
    { step: '02', title: '启动开发服务器', cmd: 'npm run dev' },
    { step: '03', title: '构建生产版本', cmd: 'npm run build' },
  ];

  steps.forEach((st, i) => {
    const y = 2.3 + i * 1.5;
    // 步骤数字圆圈
    s.addShape(prs.ShapeType.ellipse, {
      x: 0.5, y: y + 0.1, w: 0.7, h: 0.7,
      fill: { type: 'solid', color: C.accent1 },
      line: { type: 'none' },
    });
    s.addText(st.step, {
      x: 0.5, y: y + 0.1, w: 0.7, h: 0.7,
      fontSize: 14, bold: true, color: C.bg, fontFace: 'Arial',
      align: 'center', valign: 'middle',
    });
    // 标题
    s.addText(st.title, {
      x: 1.5, y, w: 3.5, h: 0.45,
      fontSize: 17, bold: true, color: C.white, fontFace: 'Microsoft YaHei',
    });
    // 代码块
    s.addShape(prs.ShapeType.roundRect, {
      x: 5.2, y: y - 0.1, w: 7.2, h: 1.1, rectRadius: 0.1,
      fill: { type: 'solid', color: '111827' },
      line: { color: C.divider, w: 1 },
    });
    s.addText(st.cmd, {
      x: 5.5, y: y - 0.05, w: 6.8, h: 1.1,
      fontSize: 14, color: C.accent1, fontFace: 'Consolas',
      valign: 'middle',
    });
  });

  // 底部连接提示
  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 6.4, w: 12.3, h: 0.45, rectRadius: 0.08,
    fill: { type: 'solid', color: C.bg2 },
    line: { color: C.accent2, w: 1 },
  });
  s.addText('✓   访问 http://localhost:5173  即可体验完整功能', {
    x: 0.7, y: 6.4, w: 12, h: 0.45,
    fontSize: 13, color: C.accent2, fontFace: 'Microsoft YaHei', valign: 'middle',
  });

  addFooter(s, 6);
}

// ═══════════════════════════════════════════════════════════
// Slide 7 — 项目结构
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s); addTopLine(s);

  s.addText('工程结构', {
    x: 0.6, y: 0.45, w: 11.5, h: 0.6,
    fontSize: 11, color: C.accent2, fontFace: 'Microsoft YaHei',
    charSpacing: 5, bold: true,
  });
  s.addText('清晰模块化的前端目录设计', {
    x: 0.6, y: 1.05, w: 11.5, h: 0.9,
    fontSize: 34, bold: true, color: C.white, fontFace: 'Microsoft YaHei Light',
  });

  // 目录树
  const tree = [
    'frontend/',
    '├── public/          静态资源',
    '├── src/',
    '│   ├── assets/      CSS 样式',
    '│   ├── components/  可复用组件',
    '│   ├── views/       页面视图',
    '│   ├── App.vue      根组件',
    '│   └── main.js      入口文件',
    '├── index.html',
    '├── package.json',
    '├── vite.config.js',
    '├── tailwind.config.js',
    '└── postcss.config.js',
  ];

  s.addShape(prs.ShapeType.roundRect, {
    x: 0.5, y: 2.1, w: 6.2, h: 5.0, rectRadius: 0.12,
    fill: { type: 'solid', color: '0A1628' },
    line: { color: C.divider, w: 1 },
  });
  s.addText(tree.join('\n'), {
    x: 0.8, y: 2.2, w: 5.7, h: 4.8,
    fontSize: 12.5, color: C.accent1, fontFace: 'Consolas',
    valign: 'top', lineSpacingMultiple: 1.5,
  });

  // 右侧说明卡片
  const notes = [
    { k: 'components/', v: '高复用性 UI 组件，\n覆盖所有功能模块' },
    { k: 'views/',       v: '五大功能页面，\n路由级组件' },
    { k: 'assets/',      v: 'Tailwind 全局样式，\n主题变量' },
  ];
  notes.forEach((n, i) => {
    const y = 2.4 + i * 1.6;
    s.addShape(prs.ShapeType.roundRect, {
      x: 7.2, y, w: 5.6, h: 1.3, rectRadius: 0.1,
      fill: { type: 'solid', color: C.bg2 },
      line: { color: C.divider, w: 1 },
    });
    s.addText(n.k, {
      x: 7.4, y: y + 0.08, w: 5.2, h: 0.4,
      fontSize: 14, bold: true, color: C.accent2, fontFace: 'Consolas',
    });
    s.addText(n.v, {
      x: 7.4, y: y + 0.5, w: 5.2, h: 0.65,
      fontSize: 12, color: C.gray, fontFace: 'Microsoft YaHei',
    });
  });

  addFooter(s, 7);
}

// ═══════════════════════════════════════════════════════════
// Slide 8 — 结尾封面
// ═══════════════════════════════════════════════════════════
{
  const s = prs.addSlide();
  addBg(s);

  // 中央光晕
  s.addShape(prs.ShapeType.ellipse, {
    x: 3.5, y: 1.2, w: 6.3, h: 5.0,
    fill: { type: 'solid', color: '0B1E45' },
    line: { type: 'none' },
  });

  // 金线
  s.addShape(prs.ShapeType.rect, {
    x: 4.8, y: 2.6, w: 3, h: 0.05,
    fill: { type: 'solid', color: C.accent2 },
    line: { type: 'none' },
  });

  s.addText('LegalAI', {
    x: 2.5, y: 2.8, w: 8, h: 1.2,
    fontSize: 64, bold: true, color: C.white,
    fontFace: 'Microsoft YaHei Light', align: 'center',
  });
  s.addText('让合规，成为竞争力', {
    x: 2.5, y: 4.1, w: 8, h: 0.65,
    fontSize: 24, color: C.accent1, fontFace: 'Microsoft YaHei',
    align: 'center',
  });

  s.addShape(prs.ShapeType.rect, {
    x: 5.2, y: 4.9, w: 2.3, h: 0.04,
    fill: { type: 'solid', color: C.accent2 },
    line: { type: 'none' },
  });

  s.addText('Thank You', {
    x: 2.5, y: 5.05, w: 8, h: 0.5,
    fontSize: 14, color: C.gray, fontFace: 'Arial',
    align: 'center', charSpacing: 6,
  });

  addGlow(s, 0.5, 0.5, 0.25, C.accent1);
  addGlow(s, 12.5, 6.5, 0.2, C.accent2);
  addGlow(s, 0.3, 6.8, 0.15, C.accent2);
  addGlow(s, 12.7, 0.3, 0.15, C.accent1);
}

// ── 保存 ──────────────────────────────────────────────────
const outPath = 'D:/法律合规/LegalAI_发布会PPT.pptx';
await prs.writeFile({ fileName: outPath });
console.log('PPT 已生成：' + outPath);

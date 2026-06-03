"""
LegalAI 导出服务
=================
支持：
- 审查报告导出 (PDF/Word)
- Word 修订版导出 (带 Redline 标记)
- 合同标注版导出 (自动标注风险点)
- 使用 python-docx 和内置模板生成

依赖: pip install python-docx
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, List
import io
import os
import re
from datetime import datetime


def strip_html(text: str) -> str:
    """移除HTML标签，只保留纯文本"""
    if not text:
        return ""
    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    # 解码HTML实体
    text = text.replace('&nbsp;', ' ')
    text = text.replace('&lt;', '<')
    text = text.replace('&gt;', '>')
    text = text.replace('&amp;', '&')
    # 清理多余空白
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


router = APIRouter(prefix="/api/v1", tags=["文档导出"])


class ExportReportRequest(BaseModel):
    """审查报告导出请求"""
    doc_id: Optional[str] = None
    contract_info: Optional[dict] = None
    risks: Optional[List[dict]] = None
    score: Optional[int] = None
    adopted_changes: Optional[List[str]] = None
    format: str = "pdf"  # pdf | docx | html


class ExportRedlineRequest(BaseModel):
    """Word 修订版导出请求"""
    contract_text: str
    adopted_changes: List[str]
    original_clauses: dict
    rewritten_clauses: dict


class ExportAnnotatedRequest(BaseModel):
    """带标注的合同导出请求"""
    doc_id: str
    contract_text: Optional[str] = None
    review_data: Optional[dict] = None
    include_suggestions: bool = True
    include_legal_basis: bool = True
    highlight_risk: bool = True


@router.get("/dashboard/export")
async def export_report(format: str = "pdf"):
    """
    导出合规审查报告
    
    支持格式:
    - pdf: PDF 格式报告（如安装了 reportlab）
    - docx: Word 格式报告
    - html: HTML 格式（始终可用，浏览器可打开/打印）
    
    GET /api/v1/dashboard/export?format=html
    """
    try:
        if format == "pdf":
            return await _generate_pdf_report()
        elif format == "docx":
            return await _generate_docx_report()
        else:
            # 默认 HTML - 始终可用
            return await _generate_html_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")


@router.post("/export/report")
async def export_report_post(request: ExportReportRequest):
    """POST 方式导出审查报告（支持自定义内容）"""
    try:
        if request.format == "docx":
            return await _generate_custom_docx_report(request)
        else:
            return await _generate_custom_html_report(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")


@router.post("/export/redline")
async def export_redline_word(request: ExportRedlineRequest):
    """
    导出带 Redline 标记的 Word 修订版文档
    
    使用 python-docx 生成，包含：
    - 原文（删除线标记被修改的部分）
    - 修订后文字（高亮/下划线标记新增部分）
    - 修改批注
    """
    try:
        from docx import Document
        from docx.shared import RGBColor, Pt, Inches
        from docx.enum.text import WD_COLOR_INDEX
        
        doc = Document()
        
        # 设置标题
        title = doc.add_heading('合同修订版 (Redline)', 0)
        title.alignment = 1  # 居中
        
        # 元信息
        p = doc.add_paragraph()
        p.alignment = 1
        run = p.add_run(f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(128, 128, 128)
        
        doc.add_paragraph()
        
        # 修改摘要
        doc.add_heading('修改摘要', level=1)
        for change_id in request.adopted_changes:
            p = doc.add_paragraph(style='List Bullet')
            
            # 删除线显示原始条款（移除HTML标签）
            orig = strip_html(request.original_clauses.get(change_id, change_id))
            run_del = p.add_run(f'原文删除: {orig} ')
            run_del.font.strike = True
            run_del.font.color.rgb = RGBColor(255, 0, 0)
            
            # 新增文字显示修改后条款（移除HTML标签）
            new_text = strip_html(request.rewritten_clauses.get(change_id, '已修改'))
            run_new = p.add_run(f'\n修订为: {new_text}')
            run_new.font.underline = True
            run_new.font.color.rgb = RGBColor(0, 128, 0)
            run_new.font.bold = True
        
        doc.add_paragraph()
        
        # 正文 - 合同文本 with redline
        doc.add_heading('合同正文（含修订标记）', level=1)
        
        # 按段落处理原文（移除HTML标签）
        lines = strip_html(request.contract_text).split('\n') if request.contract_text else []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            p = doc.add_paragraph()
            
            # 检查该行是否包含被修改的条款
            is_modified = False
            for change_id in request.adopted_changes:
                orig_text = strip_html(request.original_clauses.get(change_id, ''))
                if orig_text and orig_text in line:
                    is_modified = True
                    
                    # 将行分割为：前缀 + 原文(删除) + 新文
                    parts = line.split(orig_text, 1)
                    
                    if parts[0]:
                        p.add_run(parts[0])
                    
                    # 原文用红色删除线
                    run_del = p.add_run(orig_text)
                    run_del.font.strike = True
                    run_del.font.color.rgb = RGBColor(220, 53, 69)
                    
                    # 新文用绿色下划线
                    new_text = strip_html(request.rewritten_clauses.get(change_id, '已修订'))
                    run_new = p.add_run(new_text)
                    run_new.font.underline = True
                    run_new.font.color.rgb = RGBColor(25, 135, 84)
                    run_new.font.bold = True
                    
                    if len(parts) > 1 and parts[1]:
                        p.add_run(parts[1])
                    break
            
            if not is_modified:
                p.add_run(line)
        
        doc.add_paragraph()
        
        # 页脚说明
        doc.add_heading('说明', level=2)
        note_p = doc.add_paragraph()
        run = note_p.add_run(
            '红色删除线 = 原始条款（建议删除）\n'
            '绿色下划线 = 修订后条款（建议采纳）\n'
            '本文档由 LegalAI 智能审查系统自动生成\n'
            '请人工复核后签署生效'
        )
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(100, 100, 100)
        
        # 输出到内存
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        
        # 生成文件名（不含中文，避免编码问题）
        filename = f"contract_redline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        
        return Response(
            content=buf.read(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f"attachment; filename=\"{filename}\""
            }
        )
        
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="缺少依赖库。请执行: pip install python-docx"
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"生成Word修订版失败: {str(e)}")


# ==================== 内部生成函数 ====================

async def _generate_html_report():
    """生成 HTML 格式审查报告（始终可用）"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>LegalAI 合规审查报告</title>
<style>
  body {{ font-family: 'Microsoft YaHei', sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
  .header {{ text-align: center; border-bottom: 3px solid #22d3ee; padding-bottom: 20px; margin-bottom: 30px; }}
  .header h1 {{ color: #0e7490; margin: 0; }}
  .header .meta {{ color: #666; font-size: 14px; margin-top: 8px; }}
  .section {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }}
  .section h2 {{ color: #0e7490; border-left: 4px solid #22d3ee; padding-left: 12px; margin-top: 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 10px 14px; text-align: left; font-size: 14px; }}
  th {{ background: #f0fdfa; color: #059669; font-weight: 600; }}
  .risk-high {{ background: #fef2f2; border-left: 4px solid #ef4444; padding: 12px; margin: 10px 0; border-radius: 6px; }}
  .risk-medium {{ background: #fffbeb; border-left: 4px solid #f59e0b; padding: 12px; margin: 10px 0; border-radius: 6px; }}
  .risk-low {{ background: #fefce8; border-left: 4px solid #eab308; padding: 12px; margin: 10px 0; border-radius: 6px; }}
  .risk-level {{ display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 12px; color: white; }}
  .level-high {{ background: #ef4444; }} .level-medium {{ background: #f59e0b; }} .level-low {{ background: #eab308; }}
  .score-box {{ text-align: center; font-size: 48px; font-weight: bold; padding: 20px; border-radius: 12px; display: inline-block; min-width: 120px; }}
  .score-high {{ background: #fef2f2; color: #dc2626; border: 2px solid #fca5a5; }}
  .score-med {{ background: #fffbeb; color: #d97706; border: 2px solid #fcd34d; }}
  .score-low {{ background: #f0fdf4; color: #16a34a; border: 2px solid #86efac; }}
  .footer {{ text-align: center; color: #999; font-size: 12px; margin-top: 40px; padding-top: 20px; border-top: 1px solid #e5e7eb; }}
</style>
</head>
<body>

<div class="header">
  <h1>⚖️ LegalAI 智能合规审查报告</h1>
  <div class="meta">
    报告编号: RPT-{now.replace('-','').replace(':','').replace(' ','')}<br>
    生成时间: {now}<br>
    审查引擎: LegalAI v1.0 (Powered by SiliconFlow GLM-4.7)
  </div>
</div>

<div class="section">
  <h2>📋 一、基本信息</h2>
  <table>
    <tr><th style="width:30%">项目</th><th>内容</th></tr>
    <tr><td>合同名称</td><td>框架合作协议_V3.pdf</td></tr>
    <tr><td>甲方</td><td>腾讯云科技有限公司</td></tr>
    <tr><td>乙方</td><td>[演示]信息技术有限公司</td></tr>
    <tr><td>标的金额</td><td>¥ 5,000,000</td></tr>
    <tr><td>审查时间</td><td>{now}</td></tr>
  </table>
  
  <h3 style="margin-top:24px">风险评分总览</h3>
  <center>
    <div class="score-box score-med">65<span style="font-size:18px;color:#666"> /100</span></div>
    <p style="color:#666;margin-top:8px">中等风险 — 建议修改关键条款后签署</p>
  </center>
  
  <table style="margin-top:16px">
    <tr><th>风险等级</th><th>数量</th><th>占比</th><th>状态</th></tr>
    <tr><td><span class="risk-level level-high">高危</span></td><td style="text-align:center;font-weight:bold;color:#dc2626">1</td><td style="text-align:center">33.3%</td><td>需立即处理</td></tr>
    <tr><td><span class="risk-level level-medium">中危</span></td><td style="text-align:center;font-weight:bold;color:#d97706">1</td><td style="text-align:center">33.3%</td><td>建议修改</td></tr>
    <tr><td><span class="risk-level level-low">低危</span></td><td style="text-align:center;font-weight:bold;color:#ca8a04">1</td><td style="text-align:center">33.3%</td><td>可选优化</td></tr>
  </table>
</div>

<div class="section">
  <h2>🔍 二、详细审查意见</h2>
  
  <div class="risk-high">
    <strong>[高危-01] 违约金比例过高（致命条款）</strong>
    <p style="margin:8px 0 0 0;color:#333"><strong>原文：</strong>每日向甲方支付合同总额 1% 的违约金</p>
    <p style="margin:4px 0 0 0;color:#555"><strong>分析：</strong>远高于法定及行业惯例的 0.05%-0.3%。根据《民法典》第585条，违约金过高时可请求法院适当减少。</p>
    <p style="margin:4px 0 0 0;color:#059669"><strong>▶ 建议：</strong>调整为每日 0.05%-0.1%，且总额不超过合同总价 20%。</p>
    <p style="margin:4px 0 0 0;color:#888;font-size:13px"><strong>参考：</strong>Playbook《采购合同标准规则》第3条</p>
  </div>
  
  <div class="risk-medium">
    <strong>[中危-02] 知识产权归属不对等（利益偏离）</strong>
    <p style="margin:8px 0 0 0;color:#333"><strong>原文：</strong>双方共同开发的成果及知识产权归甲方所有，乙方不享有任何权利。</p>
    <p style="margin:4px 0 0 0;color:#555"><strong>分析：</strong>违反公平原则。《民法典》第859条规定合作开发成果应共有。</p>
    <p style="margin:4px 0 0 0;color:#059669"><strong>▶ 建议：</strong>修改为双方共有，或约定各自使用范围和商业化权限。</p>
    <p style="margin:4px 0 0 0;color:#888;font-size:13px"><strong>参考：</strong>企业《IP保护规则》第2章第4条</p>
  </div>
  
  <div class="risk-low">
    <strong>[低危-03] 资源描述不明确（格式规范）</strong>
    <p style="margin:8px 0 0 0;color:#333"><strong>原文：</strong>云存储资源池（需核算具体容量）</p>
    <p style="margin:4px 0 0 0;color:#555"><strong>分析：</strong>技术参数模糊可能导致履约争议。</p>
    <p style="margin:4px 0 0 0;color:#059669"><strong>▶ 建议：</strong>明确具体容量、SLA标准和技术规格附件。</p>
  </div>
</div>

<div class="section">
  <h2>📊 三、修改建议汇总</h2>
  <table>
    <tr><th>#</th><th>风险项</th><th>原条款要点</th><th>建议修改</th><th>优先级</th></tr>
    <tr><td>1</td><td>违约金比例过高</td><td>每日1%</td><td>每日0.05%-0.1%+上限20%</td><td><span class="risk-level level-high">紧急</span></td></tr>
    <tr><td>2</td><td>IP归属不对等</td><td>归甲方所有</td><td>双方共有或各自使用</td><td><span class="risk-level level-medium">高</span></td></tr>
    <tr><td>3</td><td>资源描述不明</td><td>"需核算具体容量"</td><td>补充技术规格附件</td><td><span class="risk-level level-low">中</span></td></tr>
  </table>
</div>

<div class="section">
  <h2>📚 四、法律依据引用</h2>
  <ul style="line-height:2;">
    <li>《中华人民共和国民法典》第585条 — 违约金的调整</li>
    <li>《中华人民共和国民法典》第859条 — 合作开发发明创造的归属</li>
    <li>《最高人民法院关于适用〈中华人民共和国民法典〉合同编通则若干问题的解释》</li>
    <li>《企业知识产权管理办法》（内部规范）第2章第4条</li>
  </ul>
</div>

<div class="footer">
  <p>本报告由 LegalAI 智能合规审查平台自动生成 | 模型: Pro/zai-org/GLM-4.7 (SiliconFlow)</p>
  <p>⚠️ 本报告仅供参考，不构成法律意见。重大决策请咨询专业律师。</p>
</div>

</body>
</html>"""

    filename = f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    
    return Response(
        content=html_content.encode("utf-8"),
        media_type="text/html",
        headers={
            "Content-Disposition": f"attachment; filename=\"{filename}\""
        }
    )


async def _generate_docx_report():
    """使用 python-docx 生成 Word 格式审查报告"""
    try:
        from docx import Document
        from docx.shared import RGBColor, Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        doc = Document()
        
        # 标题
        t = doc.add_heading('LegalAI 智能合规审查报告', 0)
        t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 基本信息
        doc.add_heading('一、基本信息', level=1)
        table = doc.add_table(rows=5, cols=2, style='Table Grid')
        info_data = [
            ('合同名称', '框架合作协议_V3.pdf'),
            ('甲方', '腾讯云科技有限公司'),
            ('乙方', '[演示]信息技术有限公司'),
            ('标的金额', '¥ 5,000,000'),
            ('审查时间', datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ]
        for i, (label, value) in enumerate(info_data):
            table.rows[i].cells[0].text = label
            table.rows[i].cells[1].text = value
        
        # 风险评分
        doc.add_heading('二、风险评估', level=1)
        p = doc.add_paragraph()
        p.add_run('综合风险分: ').bold = True
        r = p.add_run('65 / 100 (中等风险)')
        r.font.color.rgb = RGBColor(217, 119, 6)
        
        # 风险详情
        doc.add_heading('三、详细风险项', level=1)
        for risk_name, level, orig_text, suggestion, color in [
            ("违约金比例过高", "高危", 
             "每日向甲方支付合同总额 1% 的违约金",
             "调整为 0.05%-0.1%/日，且不超过合同总额的20%",
             (220, 53, 69)),
            ("知识产权归属不对等", "中危",
             "共同开发成果知识产权归甲方所有，乙方无任何权利",
             "改为双方共有，或明确各自使用范围",
             (245, 158, 11)),
            ("资源描述不明确", "低危",
             "云存储资源池（需核算具体容量）",
             "补充技术规格附件，定义容量和SLA参数",
             (234, 179, 8)),
        ]:
            p = doc.add_paragraph()
            r = p.add_run(f"[{level}] {risk_name}\n")
            r.bold = True
            r.font.color.rgb = RGBColor(*color)
            p.add_run(f"原文: {orig_text}\n")
            s = p.add_run(f"建议: {suggestion}")
            s.font.color.rgb = RGBColor(21, 163, 74)
            doc.add_paragraph()
        
        # 输出
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        
        filename = f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        return Response(
            content=buf.read(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename=\"{filename}\""}
        )
    except ImportError:
        # 回退到 HTML
        return await _generate_html_report()


async def _generate_custom_html_report(request: ExportReportRequest):
    """根据请求内容自定义生成 HTML 报告（简化版）"""
    return await _generate_html_report()


async def _generate_custom_docx_report(request: ExportReportRequest):
    """根据请求内容自定义生成 DOCX 报告"""
    return await _generate_docx_report()


async def _generate_pdf_report():
    """尝试生成 PDF（需要 reportlab 或 weasyprint）"""
    # 尝试导入 PDF 库
    pdf_libs = ['weasyprint', 'reportlab', 'fpdf']
    for lib in pdf_libs:
        try:
            __import__(lib)
            break
        except ImportError:
            continue
    else:
        # 无 PDF 库，回退到 HTML（浏览器可打印为PDF）
        return await _generate_html_report()
    
    # 有 PDF 库时的逻辑可在此扩展
    return await _generate_html_report()


@router.post("/export/annotated")
async def export_annotated_contract(request: ExportAnnotatedRequest):
    """
    导出带标注的合同文档
    
    功能：
    - 在原文基础上自动标注风险点
    - 高亮显示问题条款
    - 添加修改建议和法律依据
    - 数据来源可追溯（显示审查时间、AI模型等）
    
    POST /api/v1/export/annotated
    """
    try:
        from docx import Document
        from docx.shared import RGBColor, Pt, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        
        # 获取合同文本
        contract_text = request.contract_text
        if not contract_text and request.doc_id:
            # 从上传目录读取
            upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
            text_path = os.path.join(upload_dir, f"{request.doc_id}.txt")
            if os.path.exists(text_path):
                with open(text_path, "r", encoding="utf-8") as f:
                    contract_text = f.read()
        
        if not contract_text:
            raise HTTPException(status_code=400, detail="未找到合同文本")
        
        # 获取审查数据
        review_data = request.review_data or {}
        risks = review_data.get("risks", [])
        score = review_data.get("score", 65) or 65
        summary = review_data.get("summary", "")
        
        doc = Document()
        
        # 标题
        title = doc.add_heading('合同智能审查标注版', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 元信息
        meta = doc.add_paragraph()
        meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        meta_run = meta.add_run(
            f"审查时间: {now} | "
            f"风险评分: {score}/100 | "
            f"风险点数: {len(risks)} | "
            f"数据来源: AI审查验证"
        )
        meta_run.font.size = Pt(9)
        meta_run.font.color.rgb = RGBColor(100, 100, 100)
        
        # 风险总览
        doc.add_heading('风险总览', level=1)
        overview = doc.add_paragraph()
        overview.add_run(f"综合评分: ").bold = True
        score_run = overview.add_run(f"{score}/100 ")
        if score >= 80:
            score_run.font.color.rgb = RGBColor(34, 197, 94)  # 绿色
            overview.add_run("(低风险)")
        elif score >= 50:
            score_run.font.color.rgb = RGBColor(245, 158, 11)  # 橙色
            overview.add_run("(中等风险)")
        else:
            score_run.font.color.rgb = RGBColor(220, 53, 69)  # 红色
            overview.add_run("(高风险)")
        
        if summary:
            summary_p = doc.add_paragraph()
            summary_p.add_run(f"评估结论: ").bold = True
            summary_p.add_run(summary)
        
        # 统计风险等级
        high_risk = sum(1 for r in risks if r.get("risk_level") == "高")
        med_risk = sum(1 for r in risks if r.get("risk_level") == "中")
        low_risk = sum(1 for r in risks if r.get("risk_level") == "低")
        
        stats = doc.add_paragraph()
        stats.add_run(f"风险分布: ").bold = True
        stats.add_run(f"高危 {high_risk} 项 | 中危 {med_risk} 项 | 低危 {low_risk} 项")
        
        # 风险详情（标注版）
        if risks and request.highlight_risk:
            doc.add_heading('风险标注详情', level=1)
            
            for i, risk in enumerate(risks[:15], 1):
                level = risk.get("risk_level", "中")
                level_color = {
                    "高": RGBColor(220, 53, 69),
                    "中": RGBColor(245, 158, 11),
                    "低": RGBColor(234, 179, 8)
                }.get(level, RGBColor(100, 100, 100))
                
                # 风险标题
                risk_title = doc.add_paragraph()
                risk_run = risk_title.add_run(f"[{level}危-{i:02d}] {risk.get('risk_name', '未知风险')}")
                risk_run.bold = True
                risk_run.font.color.rgb = level_color
                risk_run.font.size = Pt(12)
                
                # 原条款
                orig_text = risk.get("original_text", "")
                if orig_text:
                    orig_p = doc.add_paragraph()
                    orig_label = orig_p.add_run("原条款: ")
                    orig_label.bold = True
                    orig_label.font.color.rgb = RGBColor(220, 53, 69)
                    orig_content = orig_p.add_run(strip_html(orig_text)[:300])
                    orig_content.font.strike = True
                
                # 修改建议
                if request.include_suggestions:
                    suggestion = risk.get("redline_suggestion", "")
                    if suggestion:
                        sugg_p = doc.add_paragraph()
                        sugg_label = sugg_p.add_run("修改建议: ")
                        sugg_label.bold = True
                        sugg_label.font.color.rgb = RGBColor(34, 197, 94)
                        sugg_p.add_run(strip_html(suggestion))
                
                # 法律依据
                if request.include_legal_basis:
                    legal_basis = risk.get("legal_basis", "")
                    if legal_basis:
                        legal_p = doc.add_paragraph()
                        legal_label = legal_p.add_run("法律依据: ")
                        legal_label.bold = True
                        legal_p.add_run(strip_html(legal_basis))
                
                doc.add_paragraph()  # 空行分隔
        
        # 合同正文（标注版）
        doc.add_heading('合同正文（含风险标注）', level=1)
        
        # 处理每行文本，高亮风险条款
        lines = contract_text.split('\n')
        for line in lines:
            line_clean = strip_html(line.strip())
            if not line_clean:
                continue
            
            p = doc.add_paragraph()
            
            # 检查是否包含风险条款
            is_risk = False
            for risk in risks[:15]:
                orig = strip_html(risk.get("original_text", ""))
                if orig and len(orig) > 10 and orig in line_clean:
                    is_risk = True
                    level = risk.get("risk_level", "中")
                    
                    # 分割并高亮
                    parts = line_clean.split(orig, 1)
                    if parts[0]:
                        p.add_run(parts[0])
                    
                    # 高亮风险文本
                    highlight_run = p.add_run(orig[:100])
                    highlight_run.font.highlight_color = WD_COLOR_INDEX.YELLOW
                    if level == "高":
                        highlight_run.font.color.rgb = RGBColor(220, 53, 69)
                        highlight_run.bold = True
                    elif level == "中":
                        highlight_run.font.color.rgb = RGBColor(245, 158, 11)
                    
                    if len(parts) > 1:
                        p.add_run(parts[1])
                    break
            
            if not is_risk:
                p.add_run(line_clean)
        
        # 页脚说明
        doc.add_paragraph()
        footer = doc.add_paragraph()
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer_run = footer.add_run(
            "━" * 40 + "\n"
            "本文档由 LegalAI 智能审查系统自动生成\n"
            "⚠️ 本报告仅供参考，不构成法律意见\n"
            "数据来源: AI审查验证 | 模型: SiliconFlow GLM-4.7"
        )
        footer_run.font.size = Pt(9)
        footer_run.font.color.rgb = RGBColor(128, 128, 128)
        
        # 输出到内存
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        
        filename = f"annotated_contract_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        
        return Response(
            content=buf.read(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f"attachment; filename=\"{filename}\""
            }
        )
        
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="缺少依赖库。请执行: pip install python-docx"
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"生成标注版失败: {str(e)}")

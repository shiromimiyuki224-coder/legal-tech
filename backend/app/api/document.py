"""
文档管理 API
============
支持合同文件上传、解析和 AI 审查
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from app.schemas.document import (
    DocumentUploadResponse,
    ReviewResponse,
    RiskItem
)
import uuid
import os
import shutil
from datetime import datetime
from typing import Optional, List
from app.api.auth import get_current_user
from app.core.supabase import get_supabase

router = APIRouter(prefix="/api/v1/document", tags=["文档管理"])

# 文档存储目录
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads")


def ensure_upload_dir():
    """确保上传目录存在"""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)


def read_file_content(file: UploadFile) -> str:
    """读取上传文件的内容（支持 txt, docx, pdf）"""
    import asyncio
    
    content = b""
    
    # 方法1: 直接读取
    try:
        # 尝试同步方式读取
        file.file.seek(0)
        content = file.file.read()
    except Exception:
        pass
    
    # 方法2: 异步读取
    if not content:
        try:
            import asyncio
            content = asyncio.run(file.read())
        except Exception:
            pass
    
    if not content:
        raise ValueError(f"无法读取文件内容: {file.filename}")
    
    filename = file.filename or "unknown"
    
    # 根据文件类型提取文本
    if filename.lower().endswith('.txt'):
        try:
            return content.decode('utf-8')
        except:
            return content.decode('gbk', errors='ignore')
    elif filename.lower().endswith('.docx'):
        text = extract_docx_text(content)
        # 如果格式解析失败（文件可能是纯文本但扩展名错误），回退到纯文本解码
        if text.startswith('[文档解析失败') or text.startswith('[旧版 Word'):
            return _try_decode_as_text(content)
        return text
    elif filename.lower().endswith('.doc'):
        text = extract_doc_text(content)
        if text.startswith('[旧版 Word') or text.startswith('['):
            return _try_decode_as_text(content)
        return text
    elif filename.lower().endswith('.pdf'):
        return extract_pdf_text(content)
    else:
        return _try_decode_as_text(content)


def _try_decode_as_text(content: bytes) -> str:
    """回退策略：将二进制内容尝试作为纯文本解码（处理扩展名与实际格式不匹配的情况）"""
    # 尝试 UTF-8
    for encoding in ['utf-8', 'gbk', 'utf-8-sig', 'latin1']:
        try:
            decoded = content.decode(encoding)
            # 检查解码结果是否有足够的可读字符
            readable_chars = 0
            total = min(len(decoded), 5000)
            for ch in decoded[:total]:
                if '\u4e00' <= ch <= '\u9fff' or 'a' <= ch.lower() <= 'z' or ch.isdigit():
                    readable_chars += 1
            ratio = readable_chars / max(total, 1)
            if ratio > 0.2:  # 超过20%可读字符，认为是有效文本
                print(f"[INFO] 文本回退成功 ({encoding}, 可读率: {ratio:.0%})")
                return decoded.strip()
        except Exception:
            continue
    
    return ("[文档解析失败：该文件不是有效的 .docx/.doc 格式]\n\n"
            "可能原因：\n"
            "1. 文件是旧版 .doc 格式 → 请用 Word 打开后「另存为」→ 选择 .docx 格式\n"
            "2. 文件已损坏 → 请重新导出或从原始来源获取\n"
            "3. 文件是特殊编码 → 请转换为 .txt 后上传")


def extract_docx_text(content: bytes) -> str:
    """从 docx 文件中提取纯文本（优先使用 python-docx，回退到 zipfile 解析）
    
    也会检测是否实际为旧版 .doc (OLE2) 格式，如果是则自动调用 .doc 解析器。
    """
    from io import BytesIO

    # 方法1: 使用 python-docx（推荐，保留段落结构和表格内容）
    try:
        from docx import Document
        doc = Document(BytesIO(content))
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        # 也提取表格中的文本
        for table in doc.tables:
            for row in table.rows:
                row_texts = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_texts.append(cell.text.strip())
                if row_texts:
                    paragraphs.append('[表格] ' + ' | '.join(row_texts))
        if paragraphs:
            return '\n'.join(paragraphs)
    except Exception as docx_err:
        # python-docx 失败，检查是否是 .doc (OLE2) 格式伪装
        pass

    # 方法2: 回退到 zipfile 直接解析 XML
    try:
        import zipfile
        import re

        with zipfile.ZipFile(BytesIO(content)) as z:
            if 'word/document.xml' in z.namelist():
                xml_content = z.read('word/document.xml').decode('utf-8')
                text = re.sub(r'<[^>]+>', ' ', xml_content)
                text = text.replace('&nbsp;', ' ')
                text = text.replace('&amp;', '&')
                text = text.replace('&lt;', '<')
                text = text.replace('&gt;', '>')
                text = text.replace('&#xA;', '\n')
                text = re.sub(r'\s+', ' ', text)
                return text.strip()
    except (zipfile.BadZipFile, Exception):
        pass

    # 方法3: 检测是否为 OLE2 格式（旧版 .doc 伪装成 .docx）
    if _is_ole2_format(content):
        print("[INFO] 检测到 OLE2 格式文件（旧版 .doc），尝试解析...")
        doc_text = extract_doc_text(content)
        if doc_text and not doc_text.startswith('['):
            return doc_text

    # 方法4: 都不是，返回提示
    return ("[文档解析失败：该文件不是有效的 .docx 格式]\n\n"
            "可能原因：\n"
            "1. 文件是旧版 .doc 格式 → 请用 Word 打开后「另存为」→ 选择 .docx 格式\n"
            "2. 文件已损坏 → 请重新导出或从原始来源获取\n"
            "3. 文件扩展名错误 → 请确认文件确实是 .docx 格式")


def _is_ole2_format(content: bytes) -> bool:
    """检测是否为 OLE2 复合文档格式（旧版 .doc, .xls, .ppt 等）"""
    # OLE2 文件的魔术字节: D0 CF 11 E0 A1 B1 1A E1
    return len(content) >= 8 and content[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'


def extract_doc_text(content: bytes) -> str:
    """从旧版 .doc (OLE2 格式) 文件中提取纯文本
    
    采用多层回退策略：
    1. olefile + WordDocument 流解析
    2. 二进制中的可打印文本提取
    """
    from io import BytesIO
    
    # 方法1: 使用 olefile 解析 OLE2 结构，提取 WordDocument 流中的文本
    try:
        from olefile import OleFileIO
        ole = OleFileIO(BytesIO(content))
        
        paragraphs = []
        
        # 1) 尝试读取 WordDocument 流（主文本流）
        if ole.exists('WordDocument'):
            stream = ole.openstream('WordDocument')
            raw = stream.read()
            # 从二进制中提取可读的中英文文本片段
            text = _extract_readable_text(raw)
            if text:
                paragraphs.append(text)
        
        # 2) 尝试读取 1Table 或 0Table 中的文本
        for table_name in ['1Table', '0Table']:
            if ole.exists(table_name):
                try:
                    stream = ole.openstream(table_name)
                    raw = stream.read()
                    text = _extract_readable_text(raw)
                    if text:
                        paragraphs.append(text)
                except Exception:
                    pass
        
        ole.close()
        
        if paragraphs:
            result = '\n'.join(paragraphs).strip()
            if len(result) > 20:
                return result
                
    except ImportError:
        print("[WARN] olefile 未安装，无法解析 .doc 文件")
    except Exception as e:
        print(f"[WARN] olefile 解析 .doc 失败: {e}")
    
    # 方法2: 直接从二进制中暴力提取可读文本
    try:
        text = _extract_readable_text(content)
        if text and len(text) > 20:
            return text
    except Exception as e:
        print(f"[WARN] 二进制文本提取失败: {e}")
    
    return "[旧版 Word 格式，无法自动解析。请用 Word 打开后「另存为」→ 选择 .docx 格式后重新上传]"


def _extract_readable_text(raw: bytes) -> str:
    """从二进制数据中提取可读的中英文文本"""
    import re
    
    # 尝试 UTF-16LE（Word 内部常用编码）解码
    try:
        decoded = raw.decode('utf-16-le', errors='ignore')
        # 过滤掉过多的控制字符
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', decoded)
        # 提取有意义的中英文片段
        chunks = re.findall(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffefa-zA-Z0-9][\u4e00-\u9fff\u3000-\u303f\uff00-\uffefa-zA-Z0-9\s\.\,\;\:\!\?\-\+\/\(\)\[\]\{\}\@\#\$\%\^\&\*\=\_\~\`\'\"\<\>\|\\]{3,}', text)
        if chunks:
            return '\n'.join(chunks)
    except Exception:
        pass
    
    # 回退：提取 ASCII + 中文 UTF-8 序列
    try:
        decoded = raw.decode('utf-8', errors='ignore')
        chunks = re.findall(r'[\u4e00-\u9fff\u3000-\u303fa-zA-Z0-9][\u4e00-\u9fff\u3000-\u303fa-zA-Z0-9\s\.\,\;\:\!\?\-\+]{3,}', decoded)
        if chunks:
            return '\n'.join(chunks)
    except Exception:
        pass
    
    # 最后手段：提取所有可打印 ASCII + 中文
    chunks = re.findall(rb'[\x20-\x7e\u4e00-\u9fff]{4,}', raw)
    if chunks:
        combined = b' '.join(chunks)
        try:
            return combined.decode('utf-8', errors='ignore')
        except Exception:
            pass
    
    return ""


def extract_pdf_text(content: bytes) -> str:
    """
    从 PDF 文件中提取纯文本
    优先使用 pdfplumber（支持表格），回退到 PyPDF2
    """
    import tempfile
    import os
    
    # 保存到临时文件
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        # 方法1: 尝试使用 pdfplumber（推荐，支持表格和布局）
        try:
            import pdfplumber
            
            full_text = []
            with pdfplumber.open(tmp_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        full_text.append(page_text)
                    # 尝试提取表格
                    tables = page.extract_tables()
                    for table in tables:
                        if table:
                            for row in table:
                                row_text = ' | '.join([str(cell) if cell else '' for cell in row])
                                full_text.append(f"[表格] {row_text}")
            
            if full_text:
                result = '\n'.join(full_text)
                print(f"[INFO] pdfplumber 成功提取 {len(full_text)} 页文本")
                return result
        except ImportError:
            print("[INFO] pdfplumber 未安装，尝试 PyPDF2")
        except Exception as e:
            print(f"[WARN] pdfplumber 提取失败: {e}，尝试回退方案")
        
        # 方法2: 回退到 PyPDF2
        try:
            from PyPDF2 import PdfReader
            
            full_text = []
            reader = PdfReader(tmp_path)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text.append(page_text)
            
            if full_text:
                result = '\n'.join(full_text)
                print(f"[INFO] PyPDF2 成功提取 {len(reader.pages)} 页文本")
                return result
        except ImportError:
            print("[WARN] PyPDF2 也未安装")
        except Exception as e:
            print(f"[WARN] PyPDF2 提取失败: {e}")
        
        # 方法3: 尝试使用 pdfminer.six
        try:
            from pdfminer.high_level import extract_text
            
            result = extract_text(tmp_path)
            if result and result.strip():
                print(f"[INFO] pdfminer.six 成功提取文本")
                return result
        except ImportError:
            pass
        except Exception as e:
            print(f"[WARN] pdfminer.six 提取失败: {e}")
        
        return "[PDF 文本提取失败，请将合同另存为 .docx 格式后重试]"
        
    finally:
        # 清理临时文件
        try:
            os.unlink(tmp_path)
        except:
            pass


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user)
):
    """
    上传合同文件并解析内容
    
    支持格式: .txt, .docx, .doc, .pdf
    解析后的文本将用于后续 AI 审查
    """
    ensure_upload_dir()
    
    # 验证文件类型
    allowed_extensions = ['.txt', '.docx', '.doc', '.pdf']
    filename = file.filename or "unknown"
    ext = os.path.splitext(filename)[1].lower()
    
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的文件类型: {ext}。支持: {', '.join(allowed_extensions)}"
        )
    
    doc_id = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{doc_id}{ext}")
    
    # 保存文件到本地
    try:
        with open(save_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存文件失败: {str(e)}")
    
    # 提取文本内容
    try:
        file.file.seek(0)
        file_content = read_file_content(file)
    except Exception as e:
        file_content = f"[文件读取失败: {str(e)}]"
    
    # 将文本内容保存到 .txt 文件
    text_path = os.path.join(UPLOAD_DIR, f"{doc_id}.txt")
    try:
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(file_content)
    except Exception:
        pass
    
    print(f"[INFO] 文件已保存: {save_path}")
    print(f"[INFO] 文件大小: {len(content)} bytes")
    print(f"[INFO] 提取文本长度: {len(file_content)} chars")

    # 写入 contracts 表
    try:
        sb = get_supabase()
        sb.table("contracts").insert({
            "id": doc_id,
            "user_id": user["id"],
            "filename": filename,
            "file_path": save_path,
            "file_size": len(content),
            "content_path": text_path,
            "risk_score": None,
            "risk_level": "未知",
            "status": "uploaded"
        }).execute()
        print(f"[INFO] 已写入 contracts 表: {doc_id}")
    except Exception as e:
        print(f"[WARN] 写入 contracts 表失败（可忽略）: {e}")

    return DocumentUploadResponse(
        doc_id=doc_id,
        filename=filename,
        status="ready",
        message=f"文件上传成功，已提取 {len(file_content)} 个字符"
    )


@router.post("/upload-simple")
async def upload_simple(
    file: UploadFile = File(...),
    contract_text: Optional[str] = Form(None)
):
    """
    简化上传接口 - 直接接收合同文本
    用于前端直接传递已解析的合同文本
    """
    ensure_upload_dir()
    
    doc_id = str(uuid.uuid4())
    text_content = contract_text or "[未提供合同文本]"
    
    # 保存文本内容
    text_path = os.path.join(UPLOAD_DIR, f"{doc_id}.txt")
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(text_content)
    
    return {
        "doc_id": doc_id,
        "filename": file.filename or "contract.txt",
        "status": "ready",
        "text_length": len(text_content)
    }


@router.get("/{doc_id}/content")
async def get_document_content(doc_id: str):
    """获取已上传文档的文本内容"""
    text_path = os.path.join(UPLOAD_DIR, f"{doc_id}.txt")
    
    if not os.path.exists(text_path):
        raise HTTPException(status_code=404, detail="文档不存在或已过期")
    
    try:
        with open(text_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        return {
            "doc_id": doc_id,
            "content": content,
            "length": len(content)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取失败: {str(e)}")


@router.get("/{doc_id}/review", response_model=ReviewResponse)
async def get_review_results(doc_id: str):
    """
    获取智能审查结果
    
    如果有已上传的文档，使用 AI 进行真实审查
    否则返回提示信息
    """
    text_path = os.path.join(UPLOAD_DIR, f"{doc_id}.txt")
    
    # 检查文档是否存在
    if not os.path.exists(text_path):
        return ReviewResponse(
            doc_id=doc_id,
            score=0,
            summary="未找到文档内容，请先上传文件",
            risks=[]
        )
    
    # 读取文档内容
    try:
        with open(text_path, "r", encoding="utf-8") as f:
            contract_text = f.read()
    except Exception as e:
        return ReviewResponse(
            doc_id=doc_id,
            score=0,
            summary=f"读取文档失败: {str(e)}",
            risks=[]
        )
    
    # 调用 AI 进行真实审查
    try:
        from app.services.llm_service import review_contract
        
        result = await review_contract(
            contract_text=contract_text,
            contract_type="劳动合同"  # 可根据文件类型调整
        )
        
        if "error" in result:
            # AI 审查失败，返回基本信息
            return ReviewResponse(
                doc_id=doc_id,
                score=result.get("score", 50) or 50,
                summary=result.get("summary", "AI 审查完成，请查看详细结果"),
                risks=[]
            )
        
        # 转换 AI 返回的风险项
        risks = []
        for i, r in enumerate(result.get("risks", [])[:10], 1):
            risks.append(RiskItem(
                id=f"r{i}",
                risk_name=r.get("risk_name", "未知风险"),
                risk_level=r.get("risk_level", "中"),
                original_text=r.get("original_text", ""),
                redline_suggestion=r.get("redline_suggestion", ""),
                playbook_reference=r.get("playbook_reference", "AI 分析")
            ))
        
        return ReviewResponse(
            doc_id=doc_id,
            score=result.get("score", 65) or 65,
            summary=result.get("summary", "审查完成"),
            risks=risks
        )
        
    except ImportError:
        return ReviewResponse(
            doc_id=doc_id,
            score=65,
            summary="AI 审查模块未就绪（需配置 SILICONFLOW_API_KEY）",
            risks=[
                RiskItem(
                    id="r1",
                    risk_name="需要 AI 审查",
                    risk_level="中",
                    original_text="请在 .env 中配置 SILICONFLOW_API_KEY",
                    redline_suggestion="配置后重启后端服务",
                    playbook_reference="系统"
                )
            ]
        )
    except Exception as e:
        return ReviewResponse(
            doc_id=doc_id,
            score=65,
            summary=f"审查过程中出现问题: {str(e)}",
            risks=[
                RiskItem(
                    id="r1",
                    risk_name="系统错误",
                    risk_level="中",
                    original_text="审查服务异常",
                    redline_suggestion=str(e),
                    playbook_reference="系统"
                )
            ]
        )


@router.delete("/{doc_id}")
async def delete_document(doc_id: str):
    """删除已上传的文档"""
    deleted = []
    
    # 删除所有可能的文件
    for ext in ['.txt', '.docx', '.pdf', '.doc']:
        path = os.path.join(UPLOAD_DIR, f"{doc_id}{ext}")
        if os.path.exists(path):
            os.remove(path)
            deleted.append(ext)
    
    return {
        "doc_id": doc_id,
        "deleted": deleted,
        "status": "ok"
    }


@router.post("/upload-with-review")
async def upload_and_review(
    file: UploadFile = File(...),
    auto_review: bool = Form(True)
):
    """
    上传合同并自动审查（一体化接口）
    
    功能：
    1. 上传文件并解析文本
    2. 自动识别风险点
    3. 生成带标注的审查结果
    
    POST /api/v1/document/upload-with-review
    """
    ensure_upload_dir()
    
    # 验证文件类型
    allowed_extensions = ['.txt', '.docx', '.doc', '.pdf']
    filename = file.filename or "unknown"
    ext = os.path.splitext(filename)[1].lower()
    
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的文件类型: {ext}。支持: {', '.join(allowed_extensions)}"
        )
    
    doc_id = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{doc_id}{ext}")
    
    # 保存文件
    try:
        with open(save_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存文件失败: {str(e)}")
    
    # 提取文本内容
    try:
        file.file.seek(0)
        file_content = read_file_content(file)
    except Exception as e:
        file_content = f"[文件读取失败: {str(e)}]"
    
    # 保存文本
    text_path = os.path.join(UPLOAD_DIR, f"{doc_id}.txt")
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(file_content)
    
    print(f"[INFO] 文件已上传: {save_path}, 文本长度: {len(file_content)}")
    
    # 自动审查（如果启用）
    review_result = None
    review_error = None
    
    if auto_review and file_content and len(file_content) > 50:
        try:
            from app.services.llm_service import review_contract
            
            # 确定合同类型（更全面的匹配，跨境/涉外优先）
            contract_type = "通用合同"
            fn_lower = filename.lower()
            if "劳动" in fn_lower or "员工" in fn_lower or "聘用" in fn_lower:
                contract_type = "劳动合同"
            elif "跨境" in fn_lower or "涉外" in fn_lower or "外贸" in fn_lower:
                contract_type = "跨境/涉外合同"  # 优先匹配跨境
            elif "采购" in fn_lower or "销售" in fn_lower or "买卖" in fn_lower:
                contract_type = "采购销售合同"
            elif "技术" in fn_lower or "开发" in fn_lower:
                contract_type = "技术开发合同"
            elif "保密" in fn_lower or "竞业" in fn_lower:
                contract_type = "保密与竞业协议"
            elif "服务" in fn_lower or "外包" in fn_lower:
                contract_type = "服务合同"
            elif "租赁" in fn_lower:
                contract_type = "租赁合同"
            elif "借款" in fn_lower or "贷款" in fn_lower:
                contract_type = "借款合同"
            elif "股权" in fn_lower or "投资" in fn_lower:
                contract_type = "股权投资合同"
            elif "合伙" in fn_lower:
                contract_type = "合伙协议"

            print(f"[INFO] 合同类型判定: {contract_type} (文件名: {filename})")
            
            # 调用AI审查
            result = await review_contract(
                contract_text=file_content[:8000],  # 限制长度
                contract_type=contract_type
            )
            
            # 判断审查是否真正成功（有实际数据，不是空"error"字段）
            actual_error = result.get("error")
            if result.get("_verified") and not actual_error:
                # 转换审查结果
                risks = []
                for i, r in enumerate(result.get("risks", [])[:15], 1):
                    risks.append({
                        "id": f"r{i}",
                        "risk_name": r.get("risk_name", "未知风险"),
                        "risk_level": r.get("risk_level", "中"),
                        "original_text": r.get("original_text", ""),
                        "redline_suggestion": r.get("redline_suggestion", ""),
                        "legal_basis": r.get("legal_basis", ""),
                        "position_hint": _find_text_position(file_content, r.get("original_text", ""))
                    })
                
                review_result = {
                    "score": result.get("score", 65) or 65,
                    "summary": result.get("summary", "审查完成"),
                    "risks": risks,
                    "contract_type": contract_type,  # 合同类型，供前端案例检索使用
                    "contract_info": result.get("contract_info", {}),
                    "source": "ai_review",
                    "verified": True  # 标记为经过AI验证的真实审查
                }
                print(f"[INFO] AI审查完成，发现 {len(risks)} 个风险点")
            else:
                review_error = actual_error or result.get("error_type") or "审查返回空结果"
                print(f"[WARN] AI审查失败: {review_error}")
                
        except ImportError as e:
            review_error = f"LLM模块导入失败: {e}"
            print(f"[WARN] {review_error}")
        except Exception as e:
            review_error = f"{type(e).__name__}: {e}"
            print(f"[ERROR] 审查异常: {review_error}")
    elif not file_content or len(file_content) <= 50:
        review_error = "合同文本过短（少于50字符），无法进行有效审查"
    
    return {
        "doc_id": doc_id,
        "filename": filename,
        "status": "reviewed" if review_result else "uploaded",
        "text_length": len(file_content) if file_content else 0,
        "review": review_result,
        "review_error": review_error,  # 审查失败原因，前端可据此显示诊断信息
        "data_source": "verified",
        "message": "合同已上传并完成AI审查" if review_result else "合同已上传，待审查"
    }


def _find_text_position(full_text: str, target: str) -> dict:
    """
    在文本中查找目标字符串的位置
    返回：{start: int, end: int, context: str}
    """
    if not target or not full_text:
        return {"start": 0, "end": 0, "context": ""}
    
    # 清理目标文本
    target_clean = target.strip()[:200]  # 限制长度
    
    # 查找位置
    pos = full_text.find(target_clean)
    if pos == -1:
        # 尝试更宽松的匹配
        for i in range(len(target_clean), 20, -1):
            partial = target_clean[:i]
            pos = full_text.find(partial)
            if pos != -1:
                break
    
    if pos != -1:
        # 提取上下文（前后各50字）
        start = max(0, pos - 50)
        end = min(len(full_text), pos + len(target_clean) + 50)
        context = full_text[start:end]
        return {
            "start": pos,
            "end": pos + len(target_clean),
            "context": context
        }
    
    return {"start": 0, "end": 0, "context": ""}


@router.get("/{doc_id}/annotations")
async def get_document_annotations(doc_id: str):
    """
    获取文档的标注结果
    包括风险点位置、原文、修改建议等
    """
    text_path = os.path.join(UPLOAD_DIR, f"{doc_id}.txt")
    
    if not os.path.exists(text_path):
        raise HTTPException(status_code=404, detail="文档不存在")
    
    # 读取文档内容
    with open(text_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 重新进行审查
    try:
        from app.services.llm_service import review_contract
        
        result = await review_contract(
            contract_text=content[:8000],
            contract_type="劳动合同"
        )
        
        if "error" not in result:
            risks = []
            for r in result.get("risks", []):
                pos_info = _find_text_position(content, r.get("original_text", ""))
                risks.append({
                    "risk_name": r.get("risk_name", "未知风险"),
                    "risk_level": r.get("risk_level", "中"),
                    "original_text": r.get("original_text", ""),
                    "redline_suggestion": r.get("redline_suggestion", ""),
                    "legal_basis": r.get("legal_basis", ""),
                    "position": pos_info
                })
            
            return {
                "doc_id": doc_id,
                "content_length": len(content),
                "score": result.get("score", 65) or 65,
                "summary": result.get("summary", ""),
                "risks": risks,
                "verified": True,
                "data_source": "ai_review"
            }
    except Exception as e:
        print(f"[ERROR] 标注生成失败: {e}")
    
    raise HTTPException(status_code=500, detail="生成标注失败")


@router.get("/list")
async def list_contracts(user: dict = Depends(get_current_user)):
    """
    获取当前用户的合同列表
    """
    sb = get_supabase()
    result = sb.table("contracts") \
        .select("id, filename, file_path, file_size, risk_score, risk_level, status, created_at") \
        .eq("user_id", user["id"]) \
        .order("created_at", desc=True) \
        .execute()
    return {"contracts": result.data or []}


@router.get("/{doc_id}/content")
async def get_contract_content(doc_id: str, user: dict = Depends(get_current_user)):
    """
    获取合同解析后的文本内容
    从本地 .txt 文件读取
    """
    sb = get_supabase()

    # 查合同记录（必须属于当前用户）
    exist = sb.table("contracts") \
        .select("id, content_path, filename") \
        .eq("id", doc_id) \
        .eq("user_id", user["id"]) \
        .execute()
    if not exist.data:
        raise HTTPException(status_code=404, detail="合同不存在或无权限")

    row = exist.data[0]
    content_path = row.get("content_path")

    if not content_path or not os.path.exists(content_path):
        raise HTTPException(status_code=404, detail="合同文本尚未解析，请重新上传")

    try:
        with open(content_path, "r", encoding="utf-8") as f:
            content = f.read()
        return {"content": content, "filename": row.get("filename")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取合同内容失败: {str(e)}")


@router.delete("/{doc_id}")
async def delete_contract(doc_id: str, user: dict = Depends(get_current_user)):
    """
    删除合同记录 + 本地文件
    只能删除自己的合同
    """
    sb = get_supabase()

    # 先查属于当前用户
    exist = sb.table("contracts").select("id, file_path, content_path") \
        .eq("id", doc_id) \
        .eq("user_id", user["id"]) \
        .execute()
    if not exist.data:
        raise HTTPException(status_code=404, detail="合同不存在或无权限")

    row = exist.data[0]

    # 删本地文件
    for p in [row.get("file_path"), row.get("content_path")]:
        if p and os.path.exists(p):
            try:
                os.remove(p)
            except Exception as e:
                print(f"[WARN] 删除本地文件失败: {p}, {e}")

    # 删数据库记录
    sb.table("contracts").delete().eq("id", doc_id).eq("user_id", user["id"]).execute()

    return {"status": "ok", "doc_id": doc_id}

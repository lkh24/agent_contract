from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional, Dict, Any
from utils import file_parser, llm_analyzer
import logging

logger = logging.getLogger("contract_app.route")

router = APIRouter(prefix="/api/v1/contract", tags=["合同分析"])

SEVERITY_MAP = {"high": "高风险", "medium": "中风险", "low": "低风险"}


def success_response(data: Optional[Dict] = None, message: str = "操作成功"):
    return {"code": 200, "message": message, "data": data}


def error_response(code: int, message: str):
    return {"code": code, "message": message, "data": None}


@router.post("/upload")
async def upload_contract(
    file: UploadFile = File(...),
    standpoint: str = Form("甲方"),
):
    logger.info(f"收到上传请求 | 文件: {file.filename} | 立场: {standpoint}")

    if standpoint not in ["甲方", "乙方", "第三方"]:
        logger.warning(f"立场参数无效: {standpoint}")
        return error_response(400, "立场参数无效，应为：甲方、乙方、第三方")

    if not file.filename.lower().endswith((".pdf", ".docx", ".txt")):
        logger.warning(f"不支持的文件类型: {file.filename}")
        return error_response(400, "不支持的文件类型，仅支持 PDF / DOCX / TXT")

    try:
        content = await file.read()
        logger.info(f"文件读取完成 | 大小: {len(content)} bytes")
        text = file_parser.get_text(file.filename, content)
        logger.info(f"文件解析完成 | 文本长度: {len(text)} 字符")
    except ValueError as e:
        logger.error(f"文件解析失败(类型错误): {e}")
        return error_response(400, str(e))
    except Exception as e:
        logger.error(f"文件解析异常: {e}", exc_info=True)
        return error_response(500, f"文件解析失败: {str(e)}")

    if not text.strip():
        logger.warning(f"文件内容为空: {file.filename}")
        return error_response(400, "文件内容为空，无法分析")

    try:
        logger.info("开始 LLM 分析...")
        result = llm_analyzer.analyze(text, standpoint)
        blank_count = len(result.get("blank_items", [])) + len(result.get("missing_clauses", []))
        risk_count = len(result.get("risks", []))
        logger.info(f"LLM 分析完成 | 合同类型: {result.get('contract_type')} | 空白项: {blank_count} | 风险项: {risk_count}")
    except Exception as e:
        logger.error(f"LLM 分析失败: {e}", exc_info=True)
        return error_response(500, f"LLM 分析失败: {str(e)}")

    blank_items = [item["content"] for item in result.get("blank_items", [])]

    # 缺失条款也归入 blankItems 展示
    for mc in result.get("missing_clauses", []):
        blank_items.append(f"【缺失条款】{mc.get('clause', '')}：{mc.get('description', '')}")

    risk_details = [
        {
            "title": r.get("title", ""),
            "level": SEVERITY_MAP.get(r.get("severity", ""), r.get("severity", "")),
            "originalQuote": r.get("original_text", ""),
            "suggestion": r.get("expert_advice", ""),
            "originalClause": r.get("comparison", {}).get("original", ""),
            "aiClause": r.get("comparison", {}).get("suggested", ""),
            "legalRefs": r.get("legal_refs", []),
        }
        for r in result.get("risks", [])
    ]

    return success_response(
        {
            "blankItems": blank_items,
            "riskDetails": risk_details,
            "contractType": result.get("contract_type", ""),
            "completenessScore": result.get("completeness_score", 0),
            "summary": result.get("summary", ""),
        },
        "分析完成",
    )

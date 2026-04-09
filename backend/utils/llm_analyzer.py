"""
合同分析器 — Pipeline 模式
规则工具由代码按序调用（确定性），LLM 只做语义风险识别和最终汇总
适配 qwen3:4b 等指令遵循能力较弱的本地小模型
"""

import json
import re
import time
import requests
import logging
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

logger = logging.getLogger("contract_app.analyzer")

from utils.langchain_tools import (
    contract_structure_parser,
    blank_item_detection,
    clause_completeness_check,
    standpoint_strategy,
)

# ── LLM 风险分析 prompt（只做语义判断，规则结果已提前计算好传入）──
RISK_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """/no_think
你是资深中国合同法律顾问。已有规则引擎提供了结构化信息，你只需完成语义层面的风险识别和法条引用。
只输出合法 JSON，不加任何 markdown 标记或解释文字。"""),
    ("human", """立场：{standpoint}
合同类型：{contract_type}
立场策略：{strategy}
缺失条款：{missing_clauses}

合同原文：
---
{contract_text}
---

请输出如下 JSON，不增减字段：
{{
  "risks": [
    {{
      "id": "RISK_001",
      "title": "风险标题，10字以内",
      "severity": "high、medium、low 选其一",
      "original_text": "合同中有问题的原文句子",
      "expert_advice": "针对{standpoint}的专业建议，80字以内",
      "legal_refs": [
        {{"law": "法律名称", "article": "第X条", "content": "条款原文，不确定请加[存疑]"}}
      ],
      "comparison": {{
        "original": "原文条款",
        "suggested": "可直接替换的完整修改条款"
      }}
    }}
  ],
  "summary": "合同整体风险简评，从{standpoint}角度，80字以内"
}}"""),
])


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL)
    cleaned = re.sub(r"```json\s*|\s*```", "", cleaned).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"未找到有效 JSON，原始输出：{raw[:300]}")
    return json.loads(cleaned[start: end + 1])


_llm_chain = None


def _get_llm_chain():
    global _llm_chain
    if _llm_chain is None:
        llm = ChatOllama(
            model="qwen3:4b",
            temperature=0,
            base_url="http://localhost:11434",
            timeout=180,
        )
        _llm_chain = RISK_PROMPT | llm | StrOutputParser()
    return _llm_chain


def analyze(text: str, standpoint: str = "甲方") -> dict:
    # ── Step 1: 规则工具按序执行（快，确定，无幻觉）──
    logger.info("[Step 1] 规则引擎开始执行")
    t0 = time.time()

    strategy_raw     = standpoint_strategy.invoke(standpoint)
    structure_raw    = contract_structure_parser.invoke(text)
    blanks_raw       = blank_item_detection.invoke(text)
    structure        = json.loads(structure_raw)
    contract_type    = structure.get("contract_type", "通用合同")
    completeness_raw = clause_completeness_check.invoke(
        {"text": text, "contract_type": contract_type}
    )

    blanks_data       = json.loads(blanks_raw)
    completeness_data = json.loads(completeness_raw)
    strategy_data     = json.loads(strategy_raw)

    logger.info(
        f"[Step 1] 规则引擎完成 ({(time.time()-t0)*1000:.0f}ms) | "
        f"合同类型: {contract_type} | "
        f"空白项: {len(blanks_data.get('blank_items', []))} | "
        f"缺失条款: {len(completeness_data.get('missing_clauses', []))} | "
        f"完整度: {completeness_data.get('completeness_score', 0)}"
    )

    # ── Step 2: LLM 做语义风险识别（只处理规则做不到的部分）──
    logger.info("[Step 2] LLM 风险分析开始（调用 qwen3:4b）")
    t1 = time.time()

    raw = _get_llm_chain().invoke({
        "standpoint":      standpoint,
        "contract_type":   contract_type,
        "strategy":        json.dumps(strategy_data, ensure_ascii=False),
        "missing_clauses": json.dumps(completeness_data.get("missing_clauses", []), ensure_ascii=False),
        "contract_text":   text,
    })
    llm_result = _parse_json(raw)

    logger.info(
        f"[Step 2] LLM 分析完成 ({(time.time()-t1)*1000:.0f}ms) | "
        f"风险项: {len(llm_result.get('risks', []))}"
    )

    # ── Step 3: 合并所有结果 ──
    return {
        "blank_items":        blanks_data.get("blank_items", []),
        "missing_clauses":    completeness_data.get("missing_clauses", []),
        "risks":              llm_result.get("risks", []),
        "completeness_score": completeness_data.get("completeness_score", 0),
        "contract_type":      contract_type,
        "summary":            llm_result.get("summary", ""),
    }

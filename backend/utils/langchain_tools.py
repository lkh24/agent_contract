"""
合同分析工具集 — 供 ReAct Agent 按需调用
规则类工具：确定性高，无幻觉
LLM 类工具：仅处理规则做不了的语义理解
"""

import re
import json
from langchain.tools import tool

# ── 法条本地知识库 ──────────────────────────────────────────────
LEGAL_REFS = {
    "付款义务": [
        {"law": "民法典", "article": "第五百九十六条", "content": "买卖合同的内容一般包括标的物的名称、数量、质量、价款、履行期限、履行地点和方式、包装方式、检验标准和方法、结算方式、合同使用的文字及其效力等条款。"},
        {"law": "民法典", "article": "第六百二十八条", "content": "买受人应当按照约定的时间支付价款。对支付时间没有约定或者约定不明确，依据本法第五百一十条的规定仍不能确定的，买受人应当在收到标的物或者提取标的物单证的同时支付。"},
    ],
    "违约责任": [
        {"law": "民法典", "article": "第五百七十七条", "content": "当事人一方不履行合同义务或者履行合同义务不符合约定的，应当承担继续履行、采取补救措施或者赔偿损失等违约责任。"},
        {"law": "民法典", "article": "第五百八十五条", "content": "当事人可以约定一方违约时应当根据违约情况向对方支付一定数额的违约金，也可以约定因违约产生的损失赔偿额的计算方法。"},
    ],
    "履行期限": [
        {"law": "民法典", "article": "第五百一十一条", "content": "当事人就有关合同内容约定不明确，依据前条规定仍不能确定的，适用下列规定：（四）履行期限不明确的，债务人可以随时履行，债权人也可以随时请求履行，但是应当给对方必要的准备时间。"},
    ],
    "争议解决": [
        {"law": "民法典", "article": "第五百零七条", "content": "合同不生效、无效、被撤销或者终止的，不影响合同中有关解决争议方法的条款的效力。"},
        {"law": "仲裁法", "article": "第四条", "content": "当事人采用仲裁方式解决纠纷，应当双方自愿，达成仲裁协议。没有仲裁协议，一方申请仲裁的，仲裁委员会不予受理。"},
    ],
    "保密义务": [
        {"law": "反不正当竞争法", "article": "第九条", "content": "经营者不得实施下列侵犯商业秘密的行为：（一）以盗窃、贿赂、欺诈、胁迫、电子侵入或者其他不正当手段获取权利人的商业秘密。"},
    ],
    "劳动报酬": [
        {"law": "劳动合同法", "article": "第十七条", "content": "劳动合同应当具备以下条款：（六）劳动报酬。"},
        {"law": "劳动法", "article": "第五十条", "content": "工资应当以货币形式按月支付给劳动者本人。不得克扣或者无故拖欠劳动者的工资。"},
    ],
    "知识产权": [
        {"law": "著作权法", "article": "第十八条", "content": "自然人为完成法人或者非法人组织工作任务所创作的作品是职务作品，除本条第二款的规定以外，著作权由作者享有，但法人或者非法人组织有权在其业务范围内优先使用。"},
    ],
}

# ── 必要条款检查清单 ────────────────────────────────────────────
REQUIRED_CLAUSES = {
    "通用合同": [
        ("合同主体",   ["甲方", "乙方", "委托方", "受托方", "出租方", "承租方"]),
        ("合同标的",   ["标的", "内容", "范围", "服务", "货物"]),
        ("履行期限",   ["期限", "日期", "有效期", "截止", "期间"]),
        ("付款条款",   ["付款", "价款", "费用", "金额", "报酬"]),
        ("违约责任",   ["违约", "赔偿", "责任", "罚款", "损失"]),
        ("争议解决",   ["争议", "仲裁", "诉讼", "管辖", "纠纷"]),
    ],
    "劳动合同": [
        ("工作内容",   ["岗位", "工作内容", "职责", "工种"]),
        ("工作地点",   ["工作地点", "工作地", "工作场所"]),
        ("工作时间",   ["工时", "工作时间", "上下班", "考勤"]),
        ("劳动报酬",   ["工资", "薪酬", "报酬", "薪资"]),
        ("社会保险",   ["社保", "社会保险", "公积金", "医保"]),
        ("劳动保护",   ["保护", "安全", "健康", "职业病"]),
        ("合同期限",   ["合同期", "期限", "试用期", "有效期"]),
    ],
    "买卖合同": [
        ("标的物",     ["货物", "商品", "产品", "物品"]),
        ("数量质量",   ["数量", "质量", "规格", "型号"]),
        ("价款",       ["价款", "价格", "金额", "单价"]),
        ("交货方式",   ["交货", "交付", "运输", "物流"]),
        ("验收",       ["验收", "检验", "检查", "质检"]),
        ("违约责任",   ["违约", "赔偿", "责任"]),
    ],
    "服务合同": [
        ("服务内容",   ["服务内容", "服务范围", "工作内容"]),
        ("服务期限",   ["服务期", "期限", "有效期"]),
        ("服务费用",   ["费用", "报酬", "价款", "服务费"]),
        ("验收标准",   ["验收", "交付标准", "完成标准"]),
        ("违约责任",   ["违约", "赔偿", "责任"]),
    ],
}


# ══════════════════════════════════════════════════════════════
# Tool 1：合同结构解析（规则引擎，确定性）
# ══════════════════════════════════════════════════════════════
@tool("contract_structure_parser")
def contract_structure_parser(text: str) -> str:
    """
    解析合同的基本结构信息：合同类型、当事人、条款列表、文本长度。
    这是第一步，其他工具的输入依赖本工具的输出。
    输入：合同全文字符串
    输出：JSON，包含 contract_type、parties、clauses、total_chars
    """
    # 提取条款标题
    clauses = re.findall(r'(第[一二三四五六七八九十百\d]+条\s*[^\n]{0,40})', text)

    # 提取当事人
    party_matches = re.findall(
        r'(甲方|乙方|委托方|受托方|出租方|承租方|雇主|员工)[：:]\s*([^\n，,]{2,30})',
        text
    )
    parties = {role: name.strip() for role, name in party_matches}

    # 推断合同类型
    type_keywords = {
        "劳动合同":   ["工资", "岗位", "社保", "试用期", "劳动者"],
        "买卖合同":   ["货物", "交货", "验收", "货款", "买受人"],
        "服务合同":   ["服务内容", "服务费", "服务期限", "委托"],
        "租赁合同":   ["租金", "租期", "押金", "房屋", "承租"],
        "借款合同":   ["借款金额", "利率", "还款", "贷款人"],
        "保密协议":   ["保密", "商业秘密", "保密信息", "泄露"],
    }
    contract_type = "通用合同"
    max_hits = 0
    for t, keywords in type_keywords.items():
        hits = sum(1 for k in keywords if k in text)
        if hits > max_hits:
            max_hits = hits
            contract_type = t

    return json.dumps({
        "contract_type": contract_type,
        "parties": parties,
        "clauses": clauses[:20],
        "total_chars": len(text),
    }, ensure_ascii=False)


# ══════════════════════════════════════════════════════════════
# Tool 2：空白待填项检测（规则引擎，确定性）
# ══════════════════════════════════════════════════════════════
@tool("blank_item_detection")
def blank_item_detection(text: str) -> str:
    """
    用规则引擎检测合同中明确的空白待填项（下划线、空括号、待定等标记）。
    结果确定性强，置信度高，不依赖 LLM。
    输入：合同全文字符串
    输出：JSON，包含 blank_items 列表
    """
    PATTERNS = [
        (r'_{3,}',                                    "下划线空白"),
        (r'[（(]\s*[）)]',                             "空括号"),
        (r'【\s*】',                                   "空方括号"),
        (r'\b(TBD|N/A)\b',                            "待定标记"),
        (r'(待定|待填|暂定|另议|另行协商|待确认)',      "待定文字"),
        (r'(金额|价款|费用)[^，,。\n]{0,8}(未定|不详|待定)', "金额未定"),
        (r'(日期|时间|期限)[^，,。\n]{0,8}(未定|待定)', "日期未定"),
        (r'(地址|住所)[^，,。\n]{0,8}(未填|未定|暂无)', "地址未填"),
    ]

    results = []
    lines = text.split('\n')
    seen = set()

    for i, line in enumerate(lines):
        line_stripped = line.strip()
        if not line_stripped or line_stripped in seen:
            continue
        for pattern, blank_type in PATTERNS:
            if re.search(pattern, line):
                seen.add(line_stripped)
                results.append({
                    "id": f"BLANK_{len(results)+1:03d}",
                    "content": line_stripped[:100],
                    "position": f"第{i+1}行",
                    "type": blank_type,
                    "confidence": 0.95,
                })
                break

    return json.dumps({"blank_items": results}, ensure_ascii=False)


# ══════════════════════════════════════════════════════════════
# Tool 3：关键条款完整性检查（规则引擎，确定性）
# ══════════════════════════════════════════════════════════════
@tool("clause_completeness_check")
def clause_completeness_check(text: str, contract_type: str = "通用合同") -> str:
    """
    对照该类型合同的必要条款清单，检查哪些条款缺失。
    这是最有价值的规则工具：客观列出缺什么，不依赖 LLM 判断。
    输入：合同全文、合同类型（来自 contract_structure_parser 的输出）
    输出：JSON，包含 present_clauses、missing_clauses、completeness_score
    """
    required = REQUIRED_CLAUSES.get(contract_type, REQUIRED_CLAUSES["通用合同"])
    missing = []
    present = []

    HIGH_SEVERITY = {"违约责任", "付款条款", "劳动报酬", "价款"}

    for clause_name, keywords in required:
        found = any(kw in text for kw in keywords)
        if found:
            present.append(clause_name)
        else:
            missing.append({
                "clause": clause_name,
                "severity": "high" if clause_name in HIGH_SEVERITY else "medium",
                "description": f"合同中未发现{clause_name}相关条款",
            })

    score = round(len(present) / len(required), 2) if required else 1.0

    return json.dumps({
        "present_clauses": present,
        "missing_clauses": missing,
        "completeness_score": score,
    }, ensure_ascii=False)


# ══════════════════════════════════════════════════════════════
# Tool 4：法条召回 + 修改建议生成（LLM 本地召回，双职责）
# ══════════════════════════════════════════════════════════════
@tool("legal_advice_with_refs")
def legal_advice_with_refs(input_json: str) -> str:
    """
    核心工具：根据合同原文条款和风险描述，召回相关法条原文并生成修改建议。
    必须在 clause_completeness_check 之后调用。
    输入：JSON 字符串，格式为：
      {"original_clause": "原文条款", "risk_description": "风险描述", "standpoint": "甲方"}
    输出：JSON，包含 legal_refs（法条列表）和 suggestion（修改建议）
    """
    import requests as req

    try:
        params = json.loads(input_json)
    except Exception:
        return json.dumps({"error": "输入格式错误，需要 JSON 字符串"}, ensure_ascii=False)

    original_clause  = params.get("original_clause", "")
    risk_description = params.get("risk_description", "")
    standpoint       = params.get("standpoint", "甲方")

    prompt = f"""/no_think
你是中国合同法律顾问。请针对以下合同条款完成两件事，只输出 JSON，不要任何解释。

合同原文：{original_clause}
风险描述：{risk_description}
委托立场：{standpoint}

请输出如下 JSON（不加 markdown 代码块）：
{{
  "legal_refs": [
    {{
      "law": "法律名称",
      "article": "第X条",
      "content": "该条款完整原文（从记忆中精确召回，如不确定请注明[存疑]）"
    }}
  ],
  "suggestion": "针对{standpoint}利益的完整修改建议条款（直接给出可用的合同语言）"
}}

要求：
1. legal_refs 列出 1-3 条最相关的真实法条，优先引用民法典、劳动合同法、消费者权益保护法等
2. suggestion 必须是可以直接替换原文的完整条款，而非泛泛建议
3. 如果某法条内容不确定，在 content 末尾加"[存疑，建议核实]"
"""

    try:
        resp = req.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "qwen3:4b",
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=120,
        )
        raw = resp.json().get("message", {}).get("content", "")
        # 清理 think 标签和 markdown
        raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
        raw = re.sub(r"```json\s*|\s*```", "", raw).strip()
        start, end = raw.find("{"), raw.rfind("}")
        if start != -1 and end != -1:
            return raw[start: end + 1]
        return json.dumps({"error": "LLM 输出解析失败", "raw": raw[:200]}, ensure_ascii=False)

    except Exception as e:
        return json.dumps({"error": f"LLM 调用失败: {str(e)}"}, ensure_ascii=False)


# ══════════════════════════════════════════════════════════════
# Tool 5：立场感知分析策略（辅助工具）
# ══════════════════════════════════════════════════════════════
@tool("standpoint_strategy")
def standpoint_strategy(standpoint: str) -> str:
    """
    根据用户立场返回分析侧重点和保护策略，指导后续风险识别的方向。
    在开始分析前调用，获取立场策略。
    输入：立场，如 "甲方"、"乙方"、"第三方"
    输出：JSON，包含分析重点和保护要点
    """
    strategies = {
        "甲方": {
            "focus": ["对方履约能力", "交付质量标准", "验收条款", "违约赔偿上限"],
            "protect": ["明确验收标准防止扯皮", "限制自身违约赔偿金额", "保留单方解除权"],
            "watch_out": ["过高违约金", "模糊的交付标准", "无限连带责任"],
        },
        "乙方": {
            "focus": ["付款时间和条件", "验收标准是否客观", "付款保障", "工作范围边界"],
            "protect": ["确保付款触发条件明确", "明确工作范围防止无限扩展", "保留停工权"],
            "watch_out": ["付款条件模糊", "单方变更权", "无上限赔偿责任"],
        },
        "第三方": {
            "focus": ["各方权利义务平衡", "中立条款", "连带责任范围"],
            "protect": ["明确自身责任边界", "避免承担连带无限责任"],
            "watch_out": ["被动承担连带责任", "权利义务严重失衡"],
        },
    }

    result = strategies.get(standpoint, strategies["第三方"])
    result["standpoint"] = standpoint
    return json.dumps(result, ensure_ascii=False)

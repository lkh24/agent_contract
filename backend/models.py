from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# 空白待填项模型
class BlankItem(BaseModel):
    id: str = Field(..., description="空白项ID")
    content: str = Field(..., description="空白项描述")
    position: str = Field(..., description="位置信息")
    confidence: float = Field(..., description="置信度", ge=0.0, le=1.0)
    type: str = Field(..., description="类型")

# 法典引用模型
class LegalReference(BaseModel):
    law: str = Field(..., description="法律名称")
    article: str = Field(..., description="条款编号")
    url: str = Field(..., description="链接地址")
    description: str = Field(..., description="条款描述")

# 风险项模型
class RiskItem(BaseModel):
    id: str = Field(..., description="风险项ID")
    title: str = Field(..., description="风险标题")
    severity: str = Field(..., description="风险等级", pattern="^(high|medium|low)$")
    original_text: str = Field(..., description="原文引用")
    expert_advice: str = Field(..., description="专家建议")
    legal_references: List[LegalReference] = Field(..., description="法典引用")
    comparison: Dict[str, str] = Field(..., description="条款对比")

# 分析结果模型
class AnalysisResult(BaseModel):
    blank_items: List[BlankItem] = Field(..., description="空白待填项列表")
    risks: List[RiskItem] = Field(..., description="风险项列表")

# 任务状态响应模型
class TaskStatusResponse(BaseModel):
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    progress: Optional[int] = Field(None, description="进度百分比")
    estimated_time: Optional[str] = Field(None, description="预计剩余时间")
    result: Optional[AnalysisResult] = Field(None, description="分析结果")
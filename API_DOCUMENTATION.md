# 合同风险探测系统 API 接口文档

## 1. 文档概述

本文档详细描述了合同风险探测系统的后端API接口规范，旨在为前端应用提供稳定、可靠的合同分析服务。

**版本**: v1.0.0  
**最后更新**: 2026-02-08  
**技术栈**: FastAPI + QwQ-Max模型

## 2. 通用规范

### 2.1 基础信息
- **Base URL**: `/api/v1/contract`
- **认证方式**: JWT Token（可选）
- **请求格式**: JSON / multipart/form-data
- **响应格式**: 统一JSON格式

### 2.2 统一响应格式
```json
{
  "code": 200,
  "message": "操作成功",
  "data": { ... }
}
```

### 2.3 错误码定义
| 状态码 | 错误码 | 描述 |
|--------|--------|------|
| 200 | SUCCESS | 操作成功 |
| 400 | VALIDATION_ERROR | 请求参数验证失败 |
| 404 | NOT_FOUND | 资源未找到 |
| 500 | SERVER_ERROR | 服务器内部错误 |

## 3. 核心API接口

### 3.1 文件上传接口
**路径**: `POST /api/v1/contract/upload`

#### 请求参数
- `file`: 合同文件 (PDF/DOCX/TXT)
- `standpoint`: 立场 (甲方/乙方/第三方)

#### 成功响应
```json
{
  "code": 200,
  "message": "文件上传成功",
  "data": {
    "task_id": "uuid_string",
    "status": "processing"
  }
}
```

### 3.2 任务状态查询接口
**路径**: `GET /api/v1/contract/status/{task_id}`

#### 成功响应 - 处理中
```json
{
  "code": 200,
  "message": "任务处理中",
  "data": {
    "task_id": "uuid_string",
    "status": "processing",
    "progress": 50
  }
}
```

#### 成功响应 - 分析完成
```json
{
  "code": 200,
  "message": "分析完成",
  "data": {
    "task_id": "uuid_string",
    "status": "completed",
    "result": {
      "blank_items": [
        {
          "id": "BLANK_001",
          "content": "合同主体信息（甲方、乙方身份未明确）",
          "position": "第3页第2段",
          "confidence": 0.95,
          "type": "主体信息"
        }
      ],
      "risks": [
        {
          "id": "RISK_001",
          "title": "无交易背景的单向付款义务",
          "severity": "high",
          "original_text": "我向你付款1111111111",
          "expert_advice": "必须明确付款对应的合同标的、双方权利义务及付款前提条件",
          "legal_references": [
            {
              "law": "民法典",
              "article": "第五百零九条",
              "url": "https://example.com/civil-code/509",
              "description": "合同履行应当遵循诚信原则"
            }
          ],
          "comparison": {
            "original": "我向你付款1111111111",
            "suggested": "基于乙方已按本合同约定完成[具体合同标的]，经甲方验收合格后，甲方向乙方支付款项人民币1111111111元"
          }
        }
      ]
    }
  }
}
```

## 4. 数据模型

### 4.1 BlankItem
- `id`: string
- `content`: string
- `position`: string
- `confidence`: number (0.0-1.0)
- `type`: string

### 4.2 RiskItem
- `id`: string
- `title`: string
- `severity`: string (high/medium/low)
- `original_text`: string
- `expert_advice`: string
- `legal_references`: array
- `comparison`: object

## 5. 稳定性保障

- 统一错误处理机制
- 请求限流：每分钟10次
- LLM调用重试：3次
- 超时控制：≤ 30秒

---
**注**: 本接口设计严格遵循"接口稳定性要求"，确保与已有前端正常集成。
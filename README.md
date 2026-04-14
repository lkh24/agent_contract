# 合同风险探测系统项目说明文档

## 1. 项目概述
**项目名称**：合同风险探测系统  
**项目目标**：通过AI技术自动识别合同文本中的空白待填项和法律风险点  
**核心价值**: 提高合同审查效率，降低法律风险，确保合同条款完整性

## 2. 系统架构
```
前端 (React/Vite) → 后端API (FastAPI) → QwQ-Max模型服务
                              ↓
                       法典知识库服务
```

## 3. 技术栈
- **前端**：React + Vite + Ant Design
- **后端**：FastAPI（Python 3.9+）
- **AI模型**：QwQ-Max（合同文本分析专用模型）
- **文件处理**：PyPDF2 + python-docx
- **部署**：Docker + Kubernetes

## 4. API接口规范

### 4.1 主要接口
| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/v1/contract/upload` | POST | 文件上传 |
| `/api/v1/contract/status/{task_id}` | GET | 任务状态查询 |
| `/api/v1/contract/analyze` | POST | 直接文本分析 |

### 4.2 统一响应格式
```json
{
  "code": 200,
  "message": "操作成功",
  "data": {
    "task_id": "uuid_string",
    "status": "completed",
    "result": { ... }
  }
}
```

## 5. 核心功能
- ✅ 文件上传与解析（PDF/DOCX/TXT）
- ✅ 空白待填项识别（置信度评分）
- ✅ 风险项识别（高/中/低三级分类）
- ✅ 法典条款关联（民法典链接）
- ✅ 条款对比视图（原文 vs 建议）

## 6. 稳定性保障
- 统一错误处理机制
- 请求限流（每分钟10次）
- LLM调用重试机制
- 超时控制（≤ 30秒）

## 7. 部署步骤
1. 安装Python 3.9+
2. 创建虚拟环境
3. 安装依赖：`pip install -r backend/requirements.txt`
4. 启动服务：`bash backend/run.sh`
5. 前端配置API地址为 `http://localhost:8000`

## 8. 开发状态
- [x] 基础API框架完成
- [x] 统一响应格式实现
- [x] 文件上传接口
- [x] 任务状态查询接口
- [ ] QwQ-Max模型集成
- [ ] 法典知识库对接
- [ ] 生产环境部署配置

---
**最后更新**：2026-02-08
# 测试API结构完整性
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="合同风险探测系统 - API结构测试")

class ApiResponse(BaseModel):
    code: int
    message: str
    data: Optional[dict] = None

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/v1/contract/upload")
async def test_upload():
    return ApiResponse(code=200, message="测试上传接口", data={"task_id": "test-123"})

@app.get("/api/v1/contract/status/{task_id}")
async def test_status(task_id: str):
    return ApiResponse(code=200, message="测试状态查询", data={
        "task_id": task_id,
        "status": "completed",
        "result": {
            "blank_items": [{"id": "test", "content": "测试空白项"}],
            "risks": [{"id": "test-risk", "title": "测试风险"}]
        }
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
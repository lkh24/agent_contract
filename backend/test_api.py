# 测试API接口结构
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="合同风险探测系统测试")

class TestResponse(BaseModel):
    status: str
    message: str
    data: Optional[dict] = None

@app.get("/test")
async def test_endpoint():
    return TestResponse(status="success", message="API服务正常运行", data={"version": "1.0.0"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
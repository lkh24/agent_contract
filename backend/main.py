from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import logging
import time

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("contract_app")

# 创建FastAPI应用
app = FastAPI(
    title="合同风险探测系统",
    description="基于 qwen3:4b 的合同文本分析服务",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    logger.info(f"→ {request.method} {request.url.path}")
    response = await call_next(request)
    cost = (time.time() - start) * 1000
    logger.info(f"← {request.method} {request.url.path} {response.status_code} ({cost:.0f}ms)")
    return response


# 健康检查接口
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# 注册路由
from routes.contract import router
app.include_router(router)


# 主启动函数
def main():
    """
    启动合同风险探测系统服务
    """
    import uvicorn
    
    # 配置UVICORN参数
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,
        workers=1,
        log_level="info"
    )


# 程序入口
if __name__ == "__main__":
    main()
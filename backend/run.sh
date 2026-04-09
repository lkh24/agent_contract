#!/bin/zsh
# 启动脚本

echo "正在启动合同风险探测系统..."
echo "环境: $(uname -a)"
echo "Python版本: $(python --version)"

# 安装依赖
echo "安装依赖..."
pip install -r requirements.txt

# 启动服务
echo "启动FastAPI服务..."
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
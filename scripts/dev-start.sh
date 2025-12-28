#!/bin/bash
# 开发环境启动脚本

echo "🌐 校园网守护者 - 开发环境启动"
echo "========================================"

# 进入项目目录
cd "$(dirname "$0")/.."

# 检查是否存在虚拟环境
if [ ! -d ".venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv .venv
fi

# 激活虚拟环境
echo "🔄 激活虚拟环境..."
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo "❌ 无法找到虚拟环境激活脚本"
    exit 1
fi

# 安装依赖
echo "📥 安装依赖..."
pip install -r requirements.txt

echo "========================================"
echo "🚀 启动应用..."
echo "📱 访问 http://127.0.0.1:5001 使用Web控制台"
echo "⏹️  按 Ctrl+C 停止服务"
echo "========================================"

# 启动应用
python auto_reconnect.py

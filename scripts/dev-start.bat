@echo off
chcp 65001 > nul
echo 🌐 校园网守护者 - 开发环境启动
echo ========================================

cd /d "%~dp0.."

if not exist ".venv" (
    echo 📦 创建虚拟环境...
    python -m venv .venv
)

echo 🔄 激活虚拟环境...
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else (
    echo ❌ 无法找到虚拟环境激活脚本
    pause
    exit /b 1
)

echo 📥 安装依赖...
pip install -r requirements.txt

echo ========================================
echo 🚀 启动应用...
echo 📱 访问 http://127.0.0.1:5001 使用Web控制台
echo ⏹️  按 Ctrl+C 停止服务
echo ========================================

python auto_reconnect.py
pause

# 开发环境启动脚本 (Windows PowerShell)

Write-Host "🌐 校园网守护者 - 开发环境启动"
Write-Host "========================================"

# 进入项目根目录
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$ScriptDir\.."

# 检查是否存在虚拟环境
if (-not (Test-Path ".venv")) {
    Write-Host "📦 创建虚拟环境..."
    python -m venv .venv
}

# 激活虚拟环境
Write-Host "🔄 激活虚拟环境..."
if (Test-Path ".venv\Scripts\Activate.ps1") {
    . .venv\Scripts\Activate.ps1
} else {
    Write-Host "❌ 无法找到虚拟环境激活脚本"
    exit 1
}

# 安装依赖
Write-Host "📥 安装依赖..."
pip install -r requirements.txt

Write-Host "========================================"
Write-Host "🚀 启动应用..."
Write-Host "📱 访问 http://127.0.0.1:5001 使用Web控制台"
Write-Host "⏹️  按 Ctrl+C 停止服务"
Write-Host "========================================"

# 启动应用
python auto_reconnect.py

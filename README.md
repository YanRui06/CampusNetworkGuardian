# 校园网守护者 (Campus Network Guardian)

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue)](https://www.python.org/)

一个简单易用的 Dr.com 校园网自动重连工具 —— **校园网守护者**。
它拥有现代化的 Web 控制台界面，支持在线配置账号、实时监控网络状态、查看运行日志，并能在断网时自动重连。

## ✨ 主要特性

- **🌐 现代化 Web 控制台**：界面美观，操作直观，支持移动端访问。
- **🔄 智能重连**：自动检测网络状态，断网即刻重连。
- **⚙️ 在线配置**：无需修改代码，直接在网页上更新账号、密码和 IP。
- **📊 实时监控**：可视化展示运行时长、重连次数和成功率。
- **📝 日志系统**：实时彩色日志，支持分类显示和一键清空。
- **🚀 多平台支持**：完美适配 Windows, macOS, Linux。

## 🚀 快速开始 (推荐)

我们提供了自动化的启动脚本，可以一键完成环境配置和启动。

### 1. 启动程序

根据您的操作系统运行相应的脚本：

- **Windows (CMD/双击)**:
  双击运行 `scripts/dev-start.bat`

- **Windows (PowerShell)**:
  ```powershell
  .\scripts\dev-start.ps1
  ```

- **Linux / macOS**:
  ```bash
  chmod +x scripts/dev-start.sh
  ./scripts/dev-start.sh
  ```

脚本会自动创建虚拟环境、安装依赖并启动服务。

### 2. 访问控制台

启动成功后，浏览器访问：[http://127.0.0.1:5001](http://127.0.0.1:5001)

### 3. 开始使用

1.  在 **"账号设置"** 面板中输入您的校园网账号、密码和本机 IP。
2.  点击 **"保存设置"**。
3.  点击顶部的 **"启动监控"** 按钮。

---

## 🛠️ 手动安装

如果您更喜欢手动控制，可以按照以下步骤操作：

1.  **安装依赖**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **启动程序**:
    ```bash
    python auto_reconnect.py
    ```

## 🔧 适配说明 (重要)

本工具默认适配通用的 Dr.com 网页认证接口。如果您的学校登录链接不同，请按以下步骤修改：

1.  **获取登录 URL**:
    - 在浏览器打开校园网登录页，按 `F12` 打开开发者工具。
    - 切换到 **Network (网络)** 标签。
    - 输入账号密码登录。
    - 找到登录请求（通常包含 `login` 或 `user_account`）。
    - 复制 **Request URL**。

2.  **修改代码**:
    - 打开 `auto_reconnect.py`。
    - 找到 `get_login_url` 函数。
    - 将 URL 替换为您学校的格式，保留 `{user_account}`, `{user_password}`, `{user_ip}` 变量。

    ```python
    def get_login_url():
        return (
            "http://您的登录地址/..."
            f"&user_account={user_account}"
            f"&user_password={user_password}"
            f"&wlan_user_ip={user_ip}"
            # ... 其他参数
        )
    ```

## 🎮 功能快捷键

| 按键 | 功能 |
| --- | --- |
| `Space` (空格) | 启动 / 停止监控 |
| `Ctrl` + `R` | 刷新页面状态 |
| `Ctrl` + `L` | 清空运行日志 |

## 📁 项目结构

```
校园网/
├── auto_reconnect.py   # 核心程序
├── requirements.txt    # 项目依赖
├── user_config.json    # 用户配置 (自动生成)
├── scripts/            # 启动脚本 (Win/Mac/Linux)
├── static/             # 静态资源 (CSS/JS)
├── templates/          # HTML 模板
└── README.md           # 说明文档
```

## 📄 许可证

本项目仅供学习与交流使用，请遵守相关网络管理规定。

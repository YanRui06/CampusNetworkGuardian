import requests
import time
import os
import threading
import json
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, request, jsonify

app = Flask(__name__)

# 全局变量
running = False
status = "未启动"
log = []
thread = None
start_time = None
reconnect_count = 0
success_count = 0

# 默认账号密码
user_account = "111111"
user_password = "111111"
user_ip = "10.65.68.3"

def get_login_url():
    return (
        "http://10.35.1.5:801/eportal/portal/login?callback=dr1003&login_method=1"
        f"&user_account=%2C0%2C{user_account}"
        f"&user_password={user_password}"
        f"&wlan_user_ip={user_ip}&wlan_user_ipv6=&wlan_user_mac=000000000000"
        "&wlan_ac_ip=&wlan_ac_name=&jsVersion=4.2.1&terminal_type=1"
        "&lang=zh-cn&v=6371&lang=zh"
    )

def add_log(message, log_type="info"):
    """添加日志条目"""
    timestamp = time.strftime('%H:%M:%S')
    log_entry = f"[{timestamp}] {message}"
    log.append(log_entry)
    
    # 保持日志数量在合理范围内
    if len(log) > 100:
        log[:] = log[-50:]  # 保留最近50条
    
    print(log_entry)  # 同时输出到控制台

def is_connected():
    """检测网络连接状态"""
    try:
        # 兼容 Windows 和 Linux/macOS
        param = "-n" if os.name == "nt" else "-c"
        command = f"ping {param} 1 www.baidu.com > nul 2>&1" if os.name == "nt" else f"ping {param} 1 www.baidu.com > /dev/null 2>&1"
        return os.system(command) == 0
    except Exception as e:
        add_log(f"网络检测失败: {e}", "error")
        return False

def relogin():
    """执行重连操作"""
    global reconnect_count, success_count
    
    try:
        reconnect_count += 1
        response = requests.get(get_login_url(), timeout=10)
        
        if response.status_code == 200:
            success_count += 1
            add_log(f"重连成功，状态码: {response.status_code}", "success")
            return True
        else:
            add_log(f"重连失败，状态码: {response.status_code}", "error")
            return False
            
    except requests.exceptions.Timeout:
        add_log("重连超时，请检查网络设置", "error")
        return False
    except requests.exceptions.ConnectionError:
        add_log("连接失败，无法访问认证服务器", "error")
        return False
    except Exception as e:
        add_log(f"重连异常: {e}", "error")
        return False

def auto_reconnect():
    """自动重连主循环"""
    global running, status, start_time
    
    start_time = datetime.now()
    add_log("自动重连服务已启动", "success")
    
    consecutive_failures = 0
    
    while running:
        try:
            if not is_connected():
                status = "断网，正在重连..."
                add_log("检测到断网，尝试重连...", "warning")
                
                if relogin():
                    consecutive_failures = 0
                    status = "重连成功"
                    time.sleep(2)  # 短暂等待
                else:
                    consecutive_failures += 1
                    if consecutive_failures >= 3:
                        add_log(f"连续{consecutive_failures}次重连失败，等待30秒后重试", "error")
                        time.sleep(30)
                    else:
                        time.sleep(10)
            else:
                if status != "网络正常":
                    add_log("网络连接正常", "success")
                status = "网络正常"
                consecutive_failures = 0
                
            time.sleep(5)  # 正常检测间隔
            
        except Exception as e:
            add_log(f"监控程序异常: {e}", "error")
            time.sleep(10)
    
    status = "已停止"
    start_time = None
    add_log("自动重连服务已停止", "info")
    status = "已停止"

@app.route("/", methods=["GET"])
def index():
    """主页面"""
    uptime = "00:00:00"
    if start_time:
        delta = datetime.now() - start_time
        hours, remainder = divmod(delta.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        uptime = f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"
    
    success_rate = 100
    if reconnect_count > 0:
        success_rate = round((success_count / reconnect_count) * 100)
    
    return render_template('index.html', 
                         status=status, 
                         running=running, 
                         user_account=user_account, 
                         user_password=user_password,
                         user_ip=user_ip,
                         uptime=uptime,
                         reconnect_count=reconnect_count,
                         success_rate=success_rate,
                         last_update=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route("/log")
def log_api():
    """获取日志API"""
    return "<br>".join(log[-20:])

@app.route("/api/status")
def api_status():
    """获取运行状态API"""
    return jsonify({
        'running': running,
        'status': status,
        'start_time': start_time.isoformat() if start_time else None,
        'reconnect_count': reconnect_count,
        'success_count': success_count,
        'uptime': (datetime.now() - start_time).total_seconds() if start_time else 0
    })

@app.route("/api/test-connection", methods=["POST"])
def api_test_connection():
    """测试网络连接API"""
    connected = is_connected()
    add_log(f"手动测试网络: {'连接正常' if connected else '连接异常'}", 
            "success" if connected else "warning")
    return jsonify({'connected': connected})

@app.route("/api/clear-logs", methods=["POST"])
def api_clear_logs():
    """清空日志API"""
    global log, reconnect_count, success_count
    log.clear()
    reconnect_count = 0
    success_count = 0
    add_log("日志已清空", "info")
    return jsonify({'success': True})
@app.route("/start", methods=["POST"])
def start():
    """启动自动重连"""
    global running, thread, status
    
    if not running:
        running = True
        status = "正在启动..."
        add_log("正在启动自动重连服务...", "info")
        
        thread = threading.Thread(target=auto_reconnect, daemon=True)
        thread.start()
        
    return redirect(url_for('index'))

@app.route("/stop", methods=["POST"])
def stop():
    """停止自动重连"""
    global running, status
    
    if running:
        running = False
        add_log("正在停止自动重连服务...", "info")
        status = "正在停止..."
        
    return redirect(url_for('index'))

@app.route("/set_account", methods=["POST"])
def set_account():
    """设置账号密码""", user_ip
    
    new_account = request.form.get("user_account", "").strip()
    new_password = request.form.get("user_password", "").strip()
    new_ip = request.form.get("user_ip", "").strip()
    
    if new_account and new_password and new_ip:
        user_account = new_account
        user_password = new_password
        user_ip = new_ip
        add_log(f"账号设置已更新: {user_account[:3]}***", "success")
    else:
        add_log("账号、密码或IP
        add_log("账号或密码不能为空", "error")
        
    return redirect(url_for('index'))

def save_config():
    """保存配置到文件"""
    config = {
        'user_ip': user_ip,
        'user_account': user_account,
        'user_password': user_password,
        'last_update': datetime.now().isoformat()
    }
    
    try:
        with open('user_config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except Exception as e:
        add_log(f"保存配置失败: {e}", "error")

def load_config():
    """从文件加载配置""", user_ip
    
    try:
        with open('user_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
            user_account = config.get('user_account', user_account)
            user_password = config.get('user_password', user_password)
            user_ip = config.get('user_ip', user_ip
            user_password = config.get('user_password', user_password)
            add_log("配置文件加载成功", "success")
    except FileNotFoundError:
        add_log("配置文件不存在，使用默认配置", "info")
    except Exception as e:
        add_log(f"加载配置失败: {e}", "error")

if __name__ == "__main__":
    # 加载用户配置
    load_config()
    
    # 添加启动日志
    add_log("校园网守护者已启动", "success")
    add_log(f"Web控制台地址: http://127.0.0.1:5001", "info")
    
    print("=" * 50)
    print("🌐 校园网守护者")
    print("=" * 50)
    print("📱 Web控制台: http://127.0.0.1:5001")
    print("🚀 服务启动中...")
    print("=" * 50)
    
    try:
        app.run(host="0.0.0.0", port=5001, debug=False)
    except KeyboardInterrupt:
        print("\n程序被用户中断")
        running = False
    except Exception as e:
        print(f"程序启动失败: {e}")
        add_log(f"程序启动失败: {e}", "error")
    finally:
        # 保存配置
        save_config()
        print("程序已退出")
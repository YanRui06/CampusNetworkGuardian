// 全局变量
let autoScroll = true;
let startTime = null;
let reconnectCount = 0;
let successCount = 0;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    startLogRefresh();
    startStatsUpdate();
});

// 初始化应用
function initializeApp() {
    // 检查运行状态
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            if (data.running) {
                startTime = new Date(data.start_time);
            }
            updateStats();
        })
        .catch(error => console.error('获取状态失败:', error));

    // 设置表单验证
    const form = document.querySelector('.settings-form');
    if (form) {
        form.addEventListener('submit', validateForm);
    }
}

// 开始日志刷新
function startLogRefresh() {
    function refreshLog() {
        fetch('/log')
            .then(response => response.text())
            .then(data => {
                const logbox = document.getElementById('logbox');
                if (data.trim()) {
                    logbox.innerHTML = formatLogs(data);
                    
                    // 自动滚动到底部
                    if (autoScroll) {
                        logbox.scrollTop = logbox.scrollHeight;
                    }
                    
                    // 更新统计数据
                    updateStatsFromLogs(data);
                } else {
                    logbox.innerHTML = '<div class="log-loading">暂无日志</div>';
                }
            })
            .catch(error => {
                console.error('刷新日志失败:', error);
                document.getElementById('logbox').innerHTML = '<div class="log-loading">日志加载失败</div>';
            });
    }
    
    // 立即刷新一次
    refreshLog();
    
    // 每2秒刷新一次
    setInterval(refreshLog, 2000);
}

// 格式化日志
function formatLogs(logData) {
    if (!logData.trim()) return '<div class="log-loading">暂无日志</div>';
    
    const lines = logData.split('<br>').filter(line => line.trim());
    return lines.map(line => {
        let className = 'log-entry';
        
        if (line.includes('重连失败') || line.includes('失败')) {
            className += ' error';
        } else if (line.includes('已启动') || line.includes('状态码: 200')) {
            className += ' success';
        } else if (line.includes('断网') || line.includes('重连')) {
            className += ' warning';
        } else {
            className += ' info';
        }
        
        return `<div class="${className}">${line}</div>`;
    }).join('');
}

// 从日志中更新统计数据
function updateStatsFromLogs(logData) {
    const lines = logData.split('<br>');
    
    // 计算重连次数
    reconnectCount = lines.filter(line => line.includes('尝试重连')).length;
    
    // 计算成功次数
    successCount = lines.filter(line => line.includes('状态码: 200')).length;
    
    updateStats();
}

// 更新统计信息
function updateStats() {
    // 更新运行时长
    if (startTime) {
        const now = new Date();
        const diff = now - startTime;
        const hours = Math.floor(diff / (1000 * 60 * 60));
        const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((diff % (1000 * 60)) / 1000);
        
        document.getElementById('uptime').textContent = 
            `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    } else {
        document.getElementById('uptime').textContent = '00:00:00';
    }
    
    // 更新重连次数
    document.getElementById('reconnect-count').textContent = reconnectCount;
    
    // 更新成功率
    const successRate = reconnectCount > 0 ? Math.round((successCount / reconnectCount) * 100) : 100;
    document.getElementById('success-rate').textContent = successRate;
    
    // 更新最后更新时间
    document.getElementById('last-update').textContent = new Date().toLocaleString('zh-CN');
}

// 开始统计更新
function startStatsUpdate() {
    setInterval(updateStats, 1000);
}

// 测试网络连接
function testConnection() {
    const button = document.getElementById('test-btn-text');
    const originalText = button.textContent;
    
    button.innerHTML = '<span class="loading"></span> 测试中...';
    
    fetch('/api/test-connection', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            button.textContent = data.connected ? '✅ 网络正常' : '❌ 网络异常';
            
            // 2秒后恢复原文本
            setTimeout(() => {
                button.textContent = originalText;
            }, 2000);
        })
        .catch(error => {
            console.error('测试网络失败:', error);
            button.textContent = '❌ 测试失败';
            
            setTimeout(() => {
                button.textContent = originalText;
            }, 2000);
        });
}

// 清空日志
function clearLogs() {
    if (confirm('确定要清空所有日志吗？')) {
        fetch('/api/clear-logs', { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('logbox').innerHTML = '<div class="log-loading">日志已清空</div>';
                    reconnectCount = 0;
                    successCount = 0;
                    updateStats();
                }
            })
            .catch(error => {
                console.error('清空日志失败:', error);
                alert('清空日志失败');
            });
    }
}

// 切换自动滚动
function toggleAutoScroll() {
    autoScroll = !autoScroll;
    const button = document.getElementById('autoscroll-btn');
    button.textContent = `自动滚动: ${autoScroll ? '开' : '关'}`;
    button.style.background = autoScroll ? '#28a745' : '#6c757d';
}

// 表单验证
function validateForm(event) {
    const account = document.getElementById('user_account').value.trim();
    const password = document.getElementById('user_password').value.trim();
    
    if (!account || !password) {
        event.preventDefault();
        alert('请填写完整的账号和密码');
        return false;
    }
    
    if (account.length < 3) {
        event.preventDefault();
        alert('账号长度至少3位');
        return false;
    }
    
    if (password.length < 6) {
        event.preventDefault();
        alert('密码长度至少6位');
        return false;
    }
    
    return true;
}

// 键盘快捷键
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + R: 刷新日志
    if ((event.ctrlKey || event.metaKey) && event.key === 'r') {
        event.preventDefault();
        location.reload();
    }
    
    // Ctrl/Cmd + L: 清空日志
    if ((event.ctrlKey || event.metaKey) && event.key === 'l') {
        event.preventDefault();
        clearLogs();
    }
    
    // 空格键: 切换运行状态
    if (event.code === 'Space' && event.target.tagName !== 'INPUT') {
        event.preventDefault();
        const startBtn = document.querySelector('button[type="submit"]:not([disabled])');
        if (startBtn) {
            startBtn.click();
        }
    }
});

// 页面可见性变化处理
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        // 页面隐藏时减少刷新频率
        console.log('页面隐藏，降低刷新频率');
    } else {
        // 页面显示时立即刷新
        console.log('页面显示，立即刷新数据');
    }
});

// 错误处理
window.addEventListener('error', function(event) {
    console.error('页面错误:', event.error);
});

// 未处理的Promise错误
window.addEventListener('unhandledrejection', function(event) {
    console.error('未处理的Promise错误:', event.reason);
});
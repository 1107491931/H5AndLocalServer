#!/bin/bash
# H5项目前后端分离 - 开发环境启动脚本

echo "🚀 启动H5项目前后端分离开发环境..."

# 动态获取本机IP地址
get_local_ip() {
    # 尝试多种方式获取IP地址
    local ip=""
    
    # 方式1: 通过ifconfig获取
    if command -v ifconfig &> /dev/null; then
        ip=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | head -1)
    fi
    
    # 方式2: 通过ip命令获取 (Linux)
    if [ -z "$ip" ] && command -v ip &> /dev/null; then
        ip=$(ip route get 1 | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}' | head -1)
    fi
    
    # 方式3: 通过hostname获取 (macOS backup)
    if [ -z "$ip" ] && command -v hostname &> /dev/null; then
        ip=$(hostname -I 2>/dev/null | awk '{print $1}')
    fi
    
    # 默认fallback
    if [ -z "$ip" ]; then
        ip="localhost"
    fi
    
    echo "$ip"
}

LOCAL_IP=$(get_local_ip)
echo "🌐 检测到本机IP地址: $LOCAL_IP"

# 检查必要的环境
if ! command -v node &> /dev/null; then
    echo "❌ Node.js 未安装，请先安装 Node.js"
    exit 1
fi

if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ Python 未安装，请先安装 Python"
    exit 1
fi

# 检查端口是否被占用并尝试释放
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "⚠️  端口 $port 被占用，正在尝试释放..."
        lsof -ti:$port | xargs kill -9 2>/dev/null
        sleep 2
    fi
}

check_port 3001
check_port 8082

echo "📦 安装后端依赖..."
cd backend
if [ ! -d "node_modules" ]; then
    npm install
fi

echo "🔥 启动后端服务 (端口:3001)..."
PORT=3001 npm run dev &
BACKEND_PID=$!

# 等待后端启动
sleep 5

echo "📦 准备前端服务..."
cd ../frontend

echo "🌐 启动前端服务 (端口:8082)..."
if command -v python3 &> /dev/null; then
    python3 -m http.server 8082 --directory public &
elif command -v python &> /dev/null; then
    python -m http.server 8082 --directory public &
fi
FRONTEND_PID=$!

# 等待前端启动
sleep 3

echo ""
echo "✅ 服务启动完成！"
echo "📱 本地前端地址: http://localhost:8082"
echo "🌐 网络前端地址: http://$LOCAL_IP:8082"
echo "📱 本地后端API: http://localhost:3001/api"
echo "🌐 网络后端API: http://$LOCAL_IP:3001/api"
echo ""
echo "📱 移动设备访问: 确保设备在同一WiFi网络，然后访问 http://$LOCAL_IP:8082"
echo ""
echo "📊 服务状态检查:"
if curl -s http://localhost:3001/api/health >/dev/null 2>&1; then
    echo "  ✅ 后端服务运行正常"
else
    echo "  ❌ 后端服务启动失败"
fi

if curl -s http://localhost:8082 >/dev/null 2>&1; then
    echo "  ✅ 前端服务运行正常"
else
    echo "  ❌ 前端服务启动失败"
fi

echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "echo '停止服务中...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT
wait 
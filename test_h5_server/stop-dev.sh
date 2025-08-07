#!/bin/bash

# H5项目前后端分离 - 停止服务脚本

echo "🛑 正在停止H5项目服务..."

# 停止后端服务 (Node.js)
echo "停止后端服务 (端口:3001)..."
BACKEND_PIDS=$(lsof -ti:3001 2>/dev/null)
if [ ! -z "$BACKEND_PIDS" ]; then
    echo "  发现后端进程: $BACKEND_PIDS"
    echo "$BACKEND_PIDS" | xargs kill -9 2>/dev/null
    echo "  ✅ 后端服务已停止"
else
    echo "  ℹ️  后端服务未运行"
fi

# 停止前端服务 (Python HTTP Server)
echo "停止前端服务 (端口:8082)..."
FRONTEND_PIDS=$(lsof -ti:8082 2>/dev/null)
if [ ! -z "$FRONTEND_PIDS" ]; then
    echo "  发现前端进程: $FRONTEND_PIDS"
    echo "$FRONTEND_PIDS" | xargs kill -9 2>/dev/null
    echo "  ✅ 前端服务已停止"
else
    echo "  ℹ️  前端服务未运行"
fi

# 停止可能的其他相关进程
echo "清理其他相关进程..."

# 停止可能的nodemon进程
NODEMON_PIDS=$(pgrep -f "nodemon.*server.js" 2>/dev/null)
if [ ! -z "$NODEMON_PIDS" ]; then
    echo "  停止nodemon进程: $NODEMON_PIDS"
    echo "$NODEMON_PIDS" | xargs kill -9 2>/dev/null
fi

# 停止可能的其他Node.js进程
NODE_PIDS=$(pgrep -f "node.*server.js" 2>/dev/null)
if [ ! -z "$NODE_PIDS" ]; then
    echo "  停止Node.js进程: $NODE_PIDS"
    echo "$NODE_PIDS" | xargs kill -9 2>/dev/null
fi

# 停止可能的其他Python HTTP服务器
PYTHON_PIDS=$(pgrep -f "python.*http.server.*8082" 2>/dev/null)
if [ ! -z "$PYTHON_PIDS" ]; then
    echo "  停止Python HTTP服务器: $PYTHON_PIDS"
    echo "$PYTHON_PIDS" | xargs kill -9 2>/dev/null
fi

echo ""
echo "🔍 验证服务状态..."

# 检查端口是否还被占用
if lsof -Pi :3001 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "  ⚠️  端口3001仍被占用"
else
    echo "  ✅ 端口3001已释放"
fi

if lsof -Pi :8082 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "  ⚠️  端口8082仍被占用"
else
    echo "  ✅ 端口8082已释放"
fi

echo ""
echo "✅ 服务停止完成！"
echo "📝 如需重新启动，请运行: ./start-dev.sh" 
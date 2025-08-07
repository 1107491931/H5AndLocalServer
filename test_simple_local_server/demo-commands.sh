#!/bin/bash

echo "============================================"
echo "🎯 Node.js服务器启动模式对比演示"
echo "============================================"
echo ""

echo "📋 可用的启动命令:"
echo ""
echo "1️⃣  npm start     - 生产模式 (推荐正式运行)"
echo "   • 使用: node server.js"
echo "   • 特点: 稳定、高效、需手动重启"
echo "   • 适用: 生产环境、演示、部署"
echo ""
echo "2️⃣  npm run dev   - 开发模式 (推荐开发调试)"
echo "   • 使用: nodemon server.js"  
echo "   • 特点: 自动重启、监听文件变化"
echo "   • 适用: 开发阶段、代码调试"
echo ""

echo "🚀 选择启动模式:"
echo "输入 1 使用生产模式 (npm start)"
echo "输入 2 使用开发模式 (npm run dev)"
echo "输入 q 退出"
echo ""

read -p "请选择 [1/2/q]: " choice

case $choice in
    1)
        echo ""
        echo "🎯 启动生产模式..."
        echo "💡 提示: 修改代码后需要手动重启服务器"
        echo ""
        npm start
        ;;
    2)
        echo ""
        echo "🎯 启动开发模式..."
        echo "💡 提示: 修改代码后会自动重启服务器"
        echo "💡 在运行时输入 'rs' 可手动重启"
        echo ""
        npm run dev
        ;;
    q|Q)
        echo "👋 退出演示"
        exit 0
        ;;
    *)
        echo "❌ 无效选择，请重新运行脚本"
        exit 1
        ;;
esac 
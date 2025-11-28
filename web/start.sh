#!/bin/bash
# Web 界面启动脚本（使用端口 3001）

echo "🚀 启动 Web 界面（端口 3001）"
echo "================================"

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js 未安装"
    echo "请访问 https://nodejs.org/ 安装 Node.js"
    exit 1
fi

echo "✓ Node.js 版本: $(node --version)"
echo "✓ npm 版本: $(npm --version)"

# 进入 web 目录
cd "$(dirname "$0")"

# 检查依赖
if [ ! -d "node_modules" ]; then
    echo "📦 安装依赖..."
    npm install
    if [ $? -ne 0 ]; then
        echo "❌ 依赖安装失败"
        exit 1
    fi
    echo "✓ 依赖安装完成"
else
    echo "✓ 依赖已安装"
fi

# 检查端口
PORT=3001
if lsof -ti:$PORT &> /dev/null; then
    echo "⚠️  端口 $PORT 被占用，尝试其他端口..."
    for p in 3002 3003 4000 5000; do
        if ! lsof -ti:$p &> /dev/null; then
            PORT=$p
            echo "✓ 使用端口 $PORT"
            break
        fi
    done
fi

# 检查配置文件
if [ ! -f "../config.yaml" ]; then
    echo "⚠️  配置文件不存在，正在创建..."
    if [ -f "../config.example.yaml" ]; then
        cp ../config.example.yaml ../config.yaml
        echo "✅ 已创建 config.yaml，请编辑配置"
    fi
fi

# 启动开发服务器
echo ""
echo "🌐 启动开发服务器..."
echo "   访问地址: http://localhost:$PORT"
echo "   按 Ctrl+C 停止服务器"
echo ""

PORT=$PORT npm run dev

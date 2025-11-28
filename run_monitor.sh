#!/bin/bash
# Roblox 监控启动脚本

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 激活虚拟环境
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ 虚拟环境已激活"
else
    echo "⚠️  虚拟环境不存在，使用系统 Python3"
fi

# 检查配置文件
if [ ! -f "config.yaml" ]; then
    echo "⚠️  配置文件不存在，正在创建..."
    if [ -f "config.example.yaml" ]; then
        cp config.example.yaml config.yaml
        echo "✓ 已创建 config.yaml，请编辑配置后重试"
        exit 1
    else
        echo "❌ 找不到 config.example.yaml"
        exit 1
    fi
fi

# 运行监控
echo "🚀 启动 Roblox 监控..."
python3 roblox_monitor_cli.py "$@"

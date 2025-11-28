#!/bin/bash
# 快速设置脚本

echo "🚀 新词监控工具 - 快速设置"
echo "================================"

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python 版本: $python_version"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装 Python 依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 安装 Playwright（如果需要 TikTok 监控）
echo "🌐 安装 Playwright..."
playwright install chromium

# 下载 NLTK 数据
echo "📚 下载 NLTK 数据..."
python3 -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"

# 创建必要的目录
echo "📁 创建目录..."
mkdir -p data logs

# 检查配置文件
if [ ! -f "config.yaml" ]; then
    echo "⚠️  配置文件不存在，正在创建..."
    cp config.example.yaml config.yaml
    echo "✅ 请编辑 config.yaml 文件配置你的设置"
else
    echo "✓ 配置文件已存在"
fi

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo "⚠️  环境变量文件不存在，正在创建..."
    cp .env.example .env
    echo "✅ 请编辑 .env 文件配置你的 API 密钥"
else
    echo "✓ 环境变量文件已存在"
fi

echo ""
echo "================================"
echo "✅ 设置完成！"
echo ""
echo "下一步："
echo "1. 编辑 config.yaml 配置监控平台"
echo "2. 编辑 .env 配置 API 密钥（如需要）"
echo "3. 运行测试: python main.py --once"
echo ""





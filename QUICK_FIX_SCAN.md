# 🚀 快速修复扫描无数据问题

## 问题诊断

扫描没有数据通常是因为：

1. **选品机器人**：Google Trends 没有飙升关键词，或所有关键词都被过滤
2. **梗雷达**：平台未配置 API key，或没有检测到 meme 模式

## ✅ 已修复的问题

1. ✅ 词根配置格式问题（"1. Translator" → "Translator"）
2. ✅ 数据文件保存问题（确保保存到正确位置）
3. ✅ 错误处理改进（即使没有数据也保存结果）

## 🔧 立即修复步骤

### 1. 检查并修复词根配置

```bash
# 查看当前配置
cat config.yaml | grep -A 10 "niche_hunter:"

# 确保格式正确（没有编号前缀）
# 正确格式：
# niche_hunter:
#   seed_words:
#     - Translator
#     - Generator
```

### 2. 重新运行扫描

**Web 界面：**
- 刷新页面
- 点击"立即扫描"按钮

**命令行：**
```bash
# 选品机器人
venv/bin/python3 niche_hunter_cli.py --once

# 梗雷达
venv/bin/python3 meme_radar_cli.py --once
```

### 3. 检查结果

```bash
# 查看数据文件
ls -la data/*.json

# 查看选品机会
cat data/niche_opportunities.json

# 查看新梗数据
cat data/meme_radar.json
```

## 📝 如果仍然没有数据

### 选品机器人

1. **Google Trends 可能真的没有数据**
   - 这是正常的，不是所有词根都有飙升关键词
   - 尝试添加更多词根：
     ```yaml
     niche_hunter:
       seed_words:
         - AI Generator
         - Image Converter
         - Text Formatter
         - Video Converter
         - PDF Tool
     ```

2. **配置 AI API key（提高成功率）**
   ```yaml
   niche_hunter:
     ai:
       provider: "openai"
       api_key: "sk-..."
   ```

### 梗雷达

1. **配置平台 API key**
   ```yaml
   platforms:
     youtube:
       enabled: true
       api_key: "YOUR_YOUTUBE_API_KEY"
   ```

2. **或者只使用 Reddit（无需 API key）**
   - Reddit 已经可以工作
   - 但可能检测不到 meme 模式

## 🎯 验证修复

修复后，检查：

1. **数据文件是否生成**
   ```bash
   ls -la data/niche_opportunities.json
   ls -la data/meme_radar.json
   ```

2. **Web 界面是否显示**
   - 刷新页面
   - 应该显示空列表或数据

3. **查看日志**
   ```bash
   tail -20 logs/niche_hunter.log
   tail -20 logs/trend_monitor.log
   ```

---

**现在重新尝试扫描，应该可以正常工作了！** 🚀



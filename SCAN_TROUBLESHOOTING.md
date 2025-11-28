# 🔍 扫描功能故障排查

## 问题：扫描没有数据

### 1. 选品机器人（Trends 扫描）没有数据

#### 可能原因：

1. **词根配置问题**
   - 词根格式不正确（如 "1. Translator" 应该改为 "Translator"）
   - 词根为空或无效

2. **Google Trends API 限制**
   - 请求频率过高被限制
   - 网络连接问题
   - Google Trends 暂时无数据

3. **AI 分析过滤**
   - 所有关键词都被 AI 过滤掉了（分数 < 3）
   - AI API key 未配置，使用规则-based 分析

#### 解决方法：

1. **检查词根配置**
   ```yaml
   niche_hunter:
     enabled: true
     seed_words:
       - Translator
       - Generator
       - Image Converter
   ```
   确保词根格式正确，没有编号前缀。

2. **检查 AI 配置**
   ```yaml
   niche_hunter:
     ai:
       provider: "openai"
       api_key: "sk-..."
   ```
   如果未配置，系统会使用规则-based 分析，可能过滤掉更多关键词。

3. **查看日志**
   ```bash
   tail -f logs/niche_hunter.log
   ```
   查看详细的抓取和分析过程。

4. **手动测试**
   ```bash
   cd /Users/fanqienigehamigua/Documents/trends
   venv/bin/python3 niche_hunter_cli.py --once
   ```

### 2. 梗雷达（热点扫描）没有数据

#### 可能原因：

1. **平台未配置**
   - YouTube API key 未配置
   - TikTok 爬虫失败
   - Twitter API 未配置

2. **数据过滤过严**
   - 没有检测到 meme 模式
   - 病毒传播分数太低

3. **数据文件未保存**
   - 文件路径错误
   - 权限问题

#### 解决方法：

1. **检查平台配置**
   ```yaml
   platforms:
     reddit:
       enabled: true
     youtube:
       enabled: true
       api_key: "YOUR_API_KEY"  # 需要配置
     tiktok:
       enabled: true
   ```

2. **检查数据文件**
   ```bash
   ls -la data/meme_radar.json
   cat data/meme_radar.json
   ```

3. **查看日志**
   ```bash
   tail -f logs/trend_monitor.log
   ```

4. **手动测试**
   ```bash
   cd /Users/fanqienigehamigua/Documents/trends
   venv/bin/python3 meme_radar_cli.py --once
   ```

## 🔧 快速修复步骤

### 步骤1：检查配置文件

```bash
cat config.yaml | grep -A 5 "niche_hunter:"
```

### 步骤2：检查数据目录

```bash
ls -la data/
```

### 步骤3：手动运行脚本

```bash
# 选品机器人
venv/bin/python3 niche_hunter_cli.py --once

# 梗雷达
venv/bin/python3 meme_radar_cli.py --once
```

### 步骤4：查看错误信息

检查终端输出和日志文件，找到具体的错误信息。

## 📝 常见错误

### 错误1：`No module named 'pytrends'`

**解决：**
```bash
venv/bin/pip install pytrends
```

### 错误2：`429 Too Many Requests`

**解决：**
- 增加延迟时间
- 减少词根数量
- 等待一段时间后重试

### 错误3：`AI API key 未配置`

**解决：**
- 配置 OpenAI API key
- 或使用规则-based 分析（可能过滤更多）

### 错误4：`未发现新关键词`

**原因：**
- Google Trends 确实没有飙升关键词
- 所有关键词都在历史记录中（已去重）

**解决：**
- 尝试不同的词根
- 检查历史记录文件

## 🎯 验证修复

修复后，重新扫描：

1. **Web 界面**：点击"立即扫描"按钮
2. **命令行**：运行 CLI 工具
3. **检查结果**：查看 `data/` 目录下的 JSON 文件

---

**如果还有问题，请提供具体的错误信息！**



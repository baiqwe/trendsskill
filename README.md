# 新词监控工具 (Trend Monitor)

一个用于捕捉社交媒体上 **Zero-Day 热词**（病毒关键词）的自动化监控工具。相比 Semrush、Ahrefs 等 SEO 工具 3-30 天的数据滞后，这个工具可以实时监控社交媒体平台上的热门趋势。

## 🎯 核心特性

- **多平台监控**：支持 Reddit、YouTube、TikTok、Twitter/X
- **Zero-Day 捕捉**：在搜索量爆发前就发现趋势
- **智能关键词提取**：使用 KeyBERT/YAKE 进行 NLP 关键词提取
- **自动过滤**：过滤通用词、低质量关键词
- **多渠道通知**：支持 Telegram、Discord、飞书、钉钉
- **数据持久化**：自动保存历史数据

## 📋 方案可行性分析

### ✅ 方案优势

1. **Reddit 监控** ⭐⭐⭐⭐⭐
   - **可行性极高**：Reddit 的 `.json` 接口完全开放，无需 API 密钥
   - **数据质量高**：Reddit 是很多梗和趋势的发源地
   - **实现简单**：只需简单的 HTTP 请求

2. **YouTube 监控** ⭐⭐⭐⭐
   - **可行性高**：官方 API 稳定，但需要 API 密钥（免费配额充足）
   - **备选方案**：pytrends 可以监控搜索趋势，无需密钥
   - **数据丰富**：视频标题、浏览量等

3. **Twitter 监控** ⭐⭐⭐
   - **可行性中等**：官方 API 收费，但可以使用第三方聚合网站
   - **推荐方案**：Trends24.in 每小时更新，抓取简单
   - **注意**：需要处理反爬虫机制

4. **TikTok 监控** ⭐⭐
   - **可行性较低**：TikTok 反爬虫机制强，Creative Center 页面结构可能变化
   - **推荐方案**：使用 Apify 等第三方服务（付费但稳定）
   - **替代方案**：Playwright/Selenium 模拟浏览器（需要维护）

### ⚠️ 潜在问题与解决方案

| 问题 | 影响 | 解决方案 |
|------|------|----------|
| TikTok 反爬虫 | 高 | 1. 使用 Playwright 模拟真实浏览器<br>2. 使用 Apify 等第三方服务<br>3. 降低抓取频率 |
| API 配额限制 | 中 | 1. 合理设置抓取频率<br>2. 使用多个 API 密钥轮换<br>3. 优先使用免费接口 |
| 页面结构变化 | 中 | 1. 使用多种选择器策略<br>2. 定期更新选择器<br>3. 添加异常处理和日志 |
| 关键词质量 | 低 | 1. 调整 NLP 参数<br>2. 优化过滤规则<br>3. 人工审核样本 |

## 🚀 快速开始

### 1. 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright（用于 TikTok 监控）
playwright install chromium

# 下载 NLTK 数据（用于 NLP）
python -c "import nltk; nltk.download('stopwords')"
```

### 2. 配置

```bash
# 复制配置文件
cp config.example.yaml config.yaml
cp .env.example .env

# 编辑配置文件
# 至少需要配置一个监控平台和通知渠道
```

### 3. 运行

```bash
# 运行一次（测试）
python main.py --once

# 定时运行（每6小时）
python main.py
```

## 📝 配置说明

### 平台配置

#### Reddit（推荐，最简单）

```yaml
platforms:
  reddit:
    enabled: true
    use_json_api: true  # 无需 API 密钥
    subreddits:
      - popular
      - GoogleTrends
```

#### YouTube

```yaml
platforms:
  youtube:
    enabled: true
    api_key: "YOUR_YOUTUBE_API_KEY"  # 需要申请
```

获取 API 密钥：https://console.cloud.google.com/

#### TikTok

```yaml
platforms:
  tiktok:
    enabled: true
    use_playwright: true
    headless: true
```

#### Twitter

```yaml
platforms:
  twitter:
    enabled: true
    trends24_url: "https://trends24.in/united-states/"
```

### 通知配置

#### Telegram

1. 创建 Bot：与 [@BotFather](https://t.me/botfather) 对话
2. 获取 Bot Token
3. 获取 Chat ID：与 [@userinfobot](https://t.me/userinfobot) 对话

```yaml
notifications:
  telegram:
    enabled: true
    bot_token: "YOUR_BOT_TOKEN"
    chat_id: "YOUR_CHAT_ID"
```

#### Discord

1. 在 Discord 服务器设置中创建 Webhook
2. 复制 Webhook URL

```yaml
notifications:
  discord:
    enabled: true
    webhook_url: "YOUR_WEBHOOK_URL"
```

## 🔧 高级配置

### NLP 参数调整

```yaml
nlp:
  method: "keybert"  # 或 "yake"
  keyphrase_ngram_range: [1, 2]  # 提取 1-2 个词的短语
  top_n: 10
  min_score: 0.3
```

### 过滤规则

```yaml
filters:
  blacklist:
    - "video"
    - "check"
    - "new"
  min_word_length: 3
  min_occurrence: 2  # 至少出现 2 次才认为是热词
```

## 📊 数据格式

监控结果保存在 `data/` 目录下，格式如下：

```json
{
  "keywords": [
    ["grimace shake", 0.85],
    ["tiktok trend", 0.72]
  ],
  "stats": {
    "reddit": 20,
    "youtube": 25,
    "tiktok": 15
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

## 🛠️ 开发与扩展

### 添加新平台

1. 在 `src/platforms/` 创建新的监控模块
2. 实现 `fetch_trending_posts()` 和 `extract_texts()` 方法
3. 在 `src/platforms/__init__.py` 中导出
4. 在 `src/trend_monitor.py` 中注册

### 添加新通知渠道

1. 在 `src/notifications/` 创建新的通知模块
2. 实现 `send_keywords()` 方法
3. 在配置文件中添加配置项

## 📈 性能优化建议

1. **并发抓取**：使用 `asyncio` 或 `multiprocessing` 并行抓取多个平台
2. **缓存机制**：避免重复抓取相同数据
3. **增量更新**：只处理新出现的关键词
4. **数据库存储**：使用 SQLite 或 PostgreSQL 替代 JSON 文件

## ⚠️ 注意事项

1. **遵守平台规则**：不要过于频繁地抓取，遵守 robots.txt
2. **API 配额**：注意 YouTube API 等服务的配额限制
3. **法律合规**：确保数据使用符合相关法律法规
4. **反爬虫**：TikTok 等平台有强反爬虫机制，建议使用官方 API 或第三方服务

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [KeyBERT](https://github.com/MaartenGr/KeyBERT) - 关键词提取
- [pytrends](https://github.com/GeneralMills/pytrends) - Google Trends API
- [Playwright](https://playwright.dev/) - 浏览器自动化





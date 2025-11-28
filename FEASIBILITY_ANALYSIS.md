# 新词监控工具 - 可行性分析报告

## 📊 方案总体评估

**总体可行性：⭐⭐⭐⭐ (4/5)**

该方案在技术上是可行的，但不同平台的实现难度和稳定性差异较大。建议采用**渐进式实施**策略，优先实现高可行性平台，逐步完善。

## 🔍 各平台详细分析

### 1. Reddit 监控 ⭐⭐⭐⭐⭐

#### 可行性评估
- **技术难度**：低
- **稳定性**：高
- **维护成本**：低
- **推荐指数**：⭐⭐⭐⭐⭐

#### 实现方案

**方案A：使用 .json 接口（推荐）**
```python
# 任何 Reddit URL + .json 即可获取数据
url = "https://www.reddit.com/r/popular/top.json?t=day&limit=20"
```

**优势：**
- ✅ 完全免费，无需 API 密钥
- ✅ 无需注册和认证
- ✅ 数据格式规范（JSON）
- ✅ 响应速度快
- ✅ 官方支持（Reddit 官方文档提到此功能）

**劣势：**
- ⚠️ 有速率限制（但通常足够使用）
- ⚠️ 需要设置合理的 User-Agent

**方案B：使用 PRAW（Python Reddit API Wrapper）**
```python
import praw
reddit = praw.Reddit(
    client_id="...",
    client_secret="...",
    user_agent="..."
)
```

**优势：**
- ✅ 功能更丰富（可获取评论、用户信息等）
- ✅ 有官方维护
- ✅ 更好的错误处理

**劣势：**
- ⚠️ 需要注册 Reddit 应用获取 API 密钥
- ⚠️ 速率限制更严格

#### 推荐策略
1. **优先使用 .json 接口**（已实现）
2. 如需更高级功能，再考虑 PRAW

#### 监控目标建议
- `r/popular` - 全站热门
- `r/GoogleTrends` - 趋势讨论
- `r/InternetIsBeautiful` - 网络热点
- `r/AdoptMeRBX` - 特定领域（根据需求调整）

---

### 2. YouTube 监控 ⭐⭐⭐⭐

#### 可行性评估
- **技术难度**：中
- **稳定性**：高
- **维护成本**：中
- **推荐指数**：⭐⭐⭐⭐

#### 实现方案

**方案A：YouTube Data API v3（主要方案）**
```python
from googleapiclient.discovery import build
youtube = build('youtube', 'v3', developerKey=api_key)
videos = youtube.videos().list(
    part='snippet,statistics',
    chart='mostPopular',
    regionCode='US',
    maxResults=25
).execute()
```

**优势：**
- ✅ 官方 API，稳定可靠
- ✅ 数据丰富（标题、浏览量、频道等）
- ✅ 免费配额充足（每天 10,000 单位）
- ✅ 支持多地区、多分类

**劣势：**
- ⚠️ 需要 Google Cloud 账号和 API 密钥
- ⚠️ 需要处理配额限制
- ⚠️ API 密钥可能泄露风险

**配额说明：**
- 免费配额：每天 10,000 单位
- `videos().list()` 消耗：1 单位
- 每次请求可获取最多 50 个视频
- **结论**：配额完全够用，每天可请求 10,000 次

**方案B：pytrends（备选方案）**
```python
from pytrends.request import TrendReq
pytrends = TrendReq(hl='en-US', tz=360)
trending = pytrends.trending_searches(pn='united_states')
```

**优势：**
- ✅ 无需 API 密钥
- ✅ 可监控搜索趋势（不仅是视频）

**劣势：**
- ⚠️ 返回的是搜索关键词，不是具体视频
- ⚠️ 数据不如 API 详细
- ⚠️ 可能有反爬虫限制

#### 推荐策略
1. **优先使用 YouTube Data API**（已实现）
2. 使用 pytrends 作为补充数据源
3. 监控多个地区（US, UK, JP 等）

---

### 3. Twitter/X 监控 ⭐⭐⭐

#### 可行性评估
- **技术难度**：中
- **稳定性**：中
- **维护成本**：中
- **推荐指数**：⭐⭐⭐

#### 实现方案

**方案A：Trends24.in（推荐，已实现）**
```python
# 抓取第三方聚合网站
url = "https://trends24.in/united-states/"
# 使用 BeautifulSoup 解析 HTML
```

**优势：**
- ✅ 完全免费
- ✅ 无需 API 密钥
- ✅ 每小时更新
- ✅ 支持多地区

**劣势：**
- ⚠️ 需要 HTML 解析（页面结构可能变化）
- ⚠️ 可能有反爬虫机制
- ⚠️ 数据不如官方 API 详细

**方案B：Twitter API v2（付费）**
```python
headers = {'Authorization': f'Bearer {bearer_token}'}
url = 'https://api.twitter.com/2/trends/by/woeid/1'
```

**优势：**
- ✅ 官方数据，最准确
- ✅ 数据丰富（推文量、增长率等）

**劣势：**
- ❌ **价格昂贵**：基础版 $100/月起
- ❌ 免费版功能受限
- ❌ 需要企业账号

#### 推荐策略
1. **优先使用 Trends24.in**（已实现）
2. 添加多种选择器策略，提高容错性
3. 定期检查页面结构变化
4. 如需更准确数据，考虑付费 API

#### 注意事项
- 设置合理的请求频率（建议每小时 1 次）
- 使用真实的 User-Agent
- 考虑使用代理轮换（如果频繁被封）

---

### 4. TikTok 监控 ⭐⭐

#### 可行性评估
- **技术难度**：高
- **稳定性**：低
- **维护成本**：高
- **推荐指数**：⭐⭐

#### 实现方案

**方案A：Playwright/Selenium 抓取 Creative Center（已实现）**
```python
# TikTok Creative Center
url = "https://ads.tiktok.com/business/creativecenter/inspiration/popular/hashtag/pc/en"
# 使用 Playwright 模拟浏览器
```

**优势：**
- ✅ 无需 API 密钥
- ✅ 数据来源官方（Creative Center）

**劣势：**
- ❌ **反爬虫机制强**：TikTok 有 Cloudflare 等防护
- ❌ 页面结构可能频繁变化
- ❌ 需要维护浏览器自动化脚本
- ❌ 性能开销大（需要启动浏览器）
- ❌ 可能被 IP 封禁

**方案B：Apify TikTok Scraper（推荐）**
- 使用现成的第三方服务
- 价格：约 $49/月起
- 稳定性高，无需维护

**方案C：TikTok Research API（官方，但限制多）**
- 仅面向学术研究
- 需要申请和审核
- 数据有延迟

#### 推荐策略
1. **短期**：使用 Playwright 实现基础功能（已实现）
2. **长期**：考虑使用 Apify 等第三方服务
3. **备选**：如果 TikTok 监控不稳定，可以暂时禁用，不影响其他平台

#### 风险缓解
- 添加重试机制
- 使用代理池
- 降低抓取频率（建议每天 1-2 次）
- 监控脚本健康状态，及时告警

---

## 🧠 NLP 关键词提取分析

### KeyBERT vs YAKE

| 特性 | KeyBERT | YAKE |
|------|---------|------|
| **原理** | 基于 BERT 嵌入 | 统计方法 |
| **准确度** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **速度** | 较慢 | 快 |
| **依赖** | transformers, sentence-transformers | 轻量级 |
| **推荐场景** | 高质量提取 | 快速提取、资源受限 |

**推荐：优先使用 KeyBERT**，如果性能有问题再考虑 YAKE。

### 参数调优建议

```python
# 推荐配置
keyphrase_ngram_range=(1, 2)  # 1-2 个词的短语
top_n=10  # 每个文档提取前 10 个
min_score=0.3  # 最低相似度
stop_words='english'  # 英文停用词
```

---

## 📈 数据流程优化建议

### 当前流程
```
平台抓取 → 文本提取 → NLP 提取 → 过滤 → 去重 → 通知
```

### 优化建议

1. **并发抓取**
   ```python
   import asyncio
   # 使用 asyncio 并行抓取多个平台
   ```

2. **增量更新**
   - 只处理新出现的关键词
   - 使用数据库存储历史数据
   - 计算关键词的增长率

3. **智能过滤**
   - 基于历史数据学习过滤规则
   - 使用机器学习模型评估关键词质量

4. **数据持久化**
   - 使用 SQLite 或 PostgreSQL
   - 支持查询和分析历史趋势

---

## ⚠️ 风险与应对

### 技术风险

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|----------|
| TikTok 反爬虫 | 高 | 中 | 使用第三方服务或降低频率 |
| API 配额超限 | 中 | 低 | 监控配额使用，设置告警 |
| 页面结构变化 | 中 | 中 | 多种选择器策略，定期检查 |
| 关键词质量低 | 低 | 低 | 调整 NLP 参数，优化过滤规则 |

### 法律风险

1. **数据使用合规**
   - ✅ 使用公开数据（Reddit、YouTube 等）
   - ✅ 遵守 robots.txt
   - ⚠️ 注意 GDPR、CCPA 等隐私法规

2. **API 使用条款**
   - ✅ 遵守各平台 API 使用条款
   - ✅ 不要用于商业爬虫服务
   - ✅ 设置合理的请求频率

---

## 🎯 实施建议

### 阶段一：MVP（最小可行产品）
1. ✅ Reddit 监控（最简单）
2. ✅ YouTube 监控（API 稳定）
3. ✅ 基础 NLP 提取
4. ✅ Telegram 通知

**预计时间**：1-2 天

### 阶段二：完善功能
1. ✅ Twitter 监控（Trends24.in）
2. ✅ 多通知渠道（Discord、飞书等）
3. ✅ 数据持久化
4. ✅ 过滤优化

**预计时间**：2-3 天

### 阶段三：高级功能
1. ⚠️ TikTok 监控（可选，稳定性待验证）
2. ⚠️ 并发抓取优化
3. ⚠️ 数据库存储
4. ⚠️ Web 仪表板

**预计时间**：3-5 天

---

## 📊 成本估算

### 开发成本
- **时间**：5-10 天（取决于功能范围）
- **技术难度**：中等

### 运行成本
- **服务器**：$5-20/月（VPS）
- **API 费用**：
  - YouTube API：免费（配额充足）
  - Twitter API：$0（使用 Trends24.in）或 $100+/月（官方 API）
  - TikTok：$0（自建）或 $49+/月（Apify）
- **总计**：$5-70/月（取决于方案选择）

---

## ✅ 结论

**该方案整体可行，建议采用渐进式实施：**

1. **立即实施**：Reddit + YouTube + 基础 NLP
2. **短期完善**：Twitter + 多通知渠道
3. **长期优化**：TikTok（如需要）+ 性能优化

**成功关键因素：**
- ✅ 选择高可行性的平台优先实施
- ✅ 建立完善的错误处理和监控机制
- ✅ 保持代码的可维护性和扩展性
- ✅ 定期更新和维护（特别是 TikTok 部分）





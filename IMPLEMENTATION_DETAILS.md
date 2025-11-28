# 实现细节补充文档

## 🔧 技术实现细节

### 1. Reddit 监控优化

#### 使用 .json 接口的最佳实践

```python
# 1. 设置合理的 User-Agent
headers = {
    'User-Agent': 'TrendMonitor/1.0 (by /u/yourusername)'
}

# 2. 处理分页（如果需要更多数据）
def fetch_all_posts(subreddit, limit=100):
    posts = []
    after = None
    while len(posts) < limit:
        url = f"https://www.reddit.com/r/{subreddit}/top.json"
        params = {'t': 'day', 'limit': 25, 'after': after}
        response = requests.get(url, params=params, headers=headers)
        data = response.json()
        posts.extend([child['data'] for child in data['data']['children']])
        after = data['data'].get('after')
        if not after:
            break
    return posts[:limit]
```

#### 监控特定时间范围

```python
# Reddit 支持的时间筛选
time_filters = {
    'hour': '过去1小时',
    'day': '过去24小时',
    'week': '过去一周',
    'month': '过去一月',
    'year': '过去一年',
    'all': '全部时间'
}
```

---

### 2. YouTube API 配额管理

#### 配额监控

```python
class YouTubeQuotaManager:
    def __init__(self, daily_limit=10000):
        self.daily_limit = daily_limit
        self.used_today = 0
        self.reset_time = datetime.now().replace(hour=0, minute=0, second=0)
    
    def check_quota(self):
        # 检查是否需要重置
        if datetime.now() > self.reset_time + timedelta(days=1):
            self.used_today = 0
            self.reset_time = datetime.now()
        
        return self.used_today < self.daily_limit
    
    def record_request(self, units=1):
        self.used_today += units
```

#### 配额消耗参考

| 操作 | 配额消耗 |
|------|----------|
| `videos().list()` | 1 单位 |
| `search().list()` | 100 单位 |
| `channels().list()` | 1 单位 |

**建议**：优先使用 `videos().list(chart='mostPopular')`，配额消耗最低。

---

### 3. TikTok Creative Center 抓取策略

#### 选择器策略（多重备选）

```python
# 策略1：按 class 名称查找
selectors = [
    'div[class*="hashtag"]',
    'span[class*="hashtag"]',
    'a[class*="hashtag"]',
    '[data-testid*="hashtag"]'
]

# 策略2：按文本模式查找
hashtag_pattern = re.compile(r'#\w+')

# 策略3：等待特定元素加载
page.wait_for_selector('div.trending-hashtags', timeout=30000)
```

#### 反爬虫应对

```python
# 1. 使用真实浏览器指纹
context = browser.new_context(
    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    viewport={'width': 1920, 'height': 1080},
    locale='en-US',
    timezone_id='America/New_York'
)

# 2. 模拟人类行为
import random
await page.wait_for_timeout(random.randint(2000, 5000))  # 随机等待

# 3. 使用代理（如果需要）
browser = p.chromium.launch(
    proxy={'server': 'http://proxy:port'}
)
```

---

### 4. NLP 关键词提取优化

#### KeyBERT 模型选择

```python
# 使用更轻量的模型（速度更快）
from keybert import KeyBERT
from sentence_transformers import SentenceTransformer

# 默认模型：all-MiniLM-L6-v2（推荐，平衡速度和准确度）
kw_model = KeyBERT()

# 更快的模型（准确度略低）
kw_model = KeyBERT(model=SentenceTransformer('paraphrase-MiniLM-L3-v2'))

# 更准确的模型（速度较慢）
kw_model = KeyBERT(model=SentenceTransformer('all-mpnet-base-v2'))
```

#### 提取策略优化

```python
# 1. 批量处理（提高效率）
def extract_batch(texts, batch_size=10):
    keywords_list = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        combined = ' '.join(batch)
        keywords = kw_model.extract_keywords(combined, top_n=5)
        keywords_list.extend(keywords)
    return keywords_list

# 2. 使用多样性（避免重复）
keywords = kw_model.extract_keywords(
    text,
    keyphrase_ngram_range=(1, 2),
    use_mmr=True,  # 最大边际相关性
    diversity=0.5  # 多样性参数
)
```

---

### 5. 过滤规则细化

#### 动态黑名单

```python
class DynamicBlacklist:
    def __init__(self):
        self.blacklist = set()
        self.load_common_words()
    
    def load_common_words(self):
        # 从文件加载
        with open('blacklist.txt', 'r') as f:
            self.blacklist.update(line.strip().lower() for line in f)
    
    def add_from_feedback(self, keyword):
        # 根据用户反馈动态添加
        self.blacklist.add(keyword.lower())
    
    def is_blacklisted(self, keyword):
        # 检查关键词或其组成部分
        words = keyword.lower().split()
        return any(word in self.blacklist for word in words)
```

#### 质量评分

```python
def calculate_quality_score(keyword, score, occurrence, platforms):
    """
    综合评分 = NLP分数 * 出现频率 * 平台多样性
    """
    frequency_score = min(occurrence / 10, 1.0)  # 归一化
    platform_score = len(platforms) / 4  # 4个平台
    quality = score * frequency_score * (0.5 + 0.5 * platform_score)
    return quality
```

---

### 6. 通知优化

#### 消息格式化

```python
def format_keywords_message(keywords, stats):
    """格式化通知消息"""
    message = "🔥 *今日热词监控*\n\n"
    
    # 添加统计信息
    message += "📊 *平台统计:*\n"
    for platform, count in stats.items():
        message += f"  • {platform}: {count} 条\n"
    
    # 添加关键词
    message += f"\n🔑 *Top {len(keywords)} 关键词:*\n"
    for i, (keyword, score) in enumerate(keywords[:10], 1):
        message += f"{i}. `{keyword}` ({score:.2f})\n"
    
    # 添加时间戳
    message += f"\n⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    return message
```

#### 通知去重

```python
class NotificationDeduplicator:
    def __init__(self, window_hours=6):
        self.sent_keywords = {}  # {keyword: timestamp}
        self.window = timedelta(hours=window_hours)
    
    def should_send(self, keyword):
        """检查是否应该发送（避免重复通知）"""
        now = datetime.now()
        if keyword in self.sent_keywords:
            last_sent = self.sent_keywords[keyword]
            if now - last_sent < self.window:
                return False
        self.sent_keywords[keyword] = now
        return True
```

---

### 7. 数据存储优化

#### SQLite 数据库设计

```python
import sqlite3
from datetime import datetime

class TrendDatabase:
    def __init__(self, db_path='trends.db'):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # 关键词表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                score REAL,
                platform TEXT,
                timestamp DATETIME,
                UNIQUE(keyword, timestamp)
            )
        ''')
        
        # 趋势表（记录关键词的历史趋势）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                date DATE,
                count INTEGER,
                avg_score REAL,
                UNIQUE(keyword, date)
            )
        ''')
        
        self.conn.commit()
    
    def save_keywords(self, keywords, platform, timestamp):
        """保存关键词"""
        cursor = self.conn.cursor()
        for keyword, score in keywords:
            cursor.execute('''
                INSERT OR IGNORE INTO keywords (keyword, score, platform, timestamp)
                VALUES (?, ?, ?, ?)
            ''', (keyword, score, platform, timestamp))
        self.conn.commit()
    
    def get_trending_keywords(self, days=7, min_growth=0.5):
        """获取趋势上升的关键词"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT keyword, 
                   (MAX(count) - MIN(count)) * 1.0 / MAX(count) as growth_rate
            FROM trends
            WHERE date >= date('now', '-' || ? || ' days')
            GROUP BY keyword
            HAVING growth_rate >= ?
            ORDER BY growth_rate DESC
        ''', (days, min_growth))
        return cursor.fetchall()
```

---

### 8. 错误处理与重试

#### 重试装饰器

```python
from functools import wraps
import time
import random

def retry(max_attempts=3, backoff_factor=2, exceptions=(Exception,)):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts - 1:
                        raise
                    wait_time = backoff_factor ** attempt + random.uniform(0, 1)
                    logger.warning(f"尝试 {attempt + 1}/{max_attempts} 失败，{wait_time:.2f}秒后重试: {e}")
                    time.sleep(wait_time)
        return wrapper
    return decorator

# 使用示例
@retry(max_attempts=3, exceptions=(requests.RequestException,))
def fetch_reddit_posts(subreddit):
    # ...
    pass
```

---

### 9. 性能优化

#### 异步并发抓取

```python
import asyncio
import aiohttp

async def fetch_platform_async(platform, monitor):
    """异步抓取单个平台"""
    try:
        posts = await asyncio.to_thread(monitor.fetch_trending_posts)
        return platform, posts
    except Exception as e:
        logger.error(f"{platform} 抓取失败: {e}")
        return platform, []

async def fetch_all_platforms_async(monitors):
    """并发抓取所有平台"""
    tasks = [
        fetch_platform_async(name, monitor)
        for name, monitor in monitors.items()
    ]
    results = await asyncio.gather(*tasks)
    return dict(results)

# 使用
results = asyncio.run(fetch_all_platforms_async(monitors))
```

---

### 10. 监控与告警

#### 健康检查

```python
class HealthChecker:
    def __init__(self, monitors):
        self.monitors = monitors
        self.last_success = {}
        self.failure_count = {}
    
    def check_health(self):
        """检查所有平台健康状态"""
        health_status = {}
        for name, monitor in self.monitors.items():
            try:
                # 尝试抓取少量数据测试
                posts = monitor.fetch_trending_posts()
                if posts:
                    health_status[name] = 'healthy'
                    self.last_success[name] = datetime.now()
                    self.failure_count[name] = 0
                else:
                    health_status[name] = 'no_data'
            except Exception as e:
                health_status[name] = 'error'
                self.failure_count[name] = self.failure_count.get(name, 0) + 1
                logger.error(f"{name} 健康检查失败: {e}")
        
        return health_status
    
    def should_alert(self, platform):
        """判断是否需要告警"""
        if self.failure_count.get(platform, 0) >= 3:
            return True
        if platform in self.last_success:
            time_since_success = datetime.now() - self.last_success[platform]
            if time_since_success > timedelta(hours=12):
                return True
        return False
```

---

## 🚀 部署建议

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 安装 Playwright
RUN playwright install chromium

# 复制代码
COPY . .

# 运行
CMD ["python", "main.py"]
```

### 定时任务（Cron）

```bash
# 每6小时运行一次
0 */6 * * * cd /path/to/trends && /usr/bin/python3 main.py --once >> /var/log/trend_monitor.log 2>&1
```

### Systemd 服务

```ini
[Unit]
Description=Trend Monitor Service
After=network.target

[Service]
Type=simple
User=trendmonitor
WorkingDirectory=/opt/trends
ExecStart=/usr/bin/python3 /opt/trends/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

---

## 📝 测试建议

### 单元测试

```python
import unittest
from src.platforms.reddit_monitor import RedditMonitor

class TestRedditMonitor(unittest.TestCase):
    def setUp(self):
        self.config = Config('config.yaml')
        self.monitor = RedditMonitor(self.config)
    
    def test_fetch_posts(self):
        posts = self.monitor.fetch_trending_posts()
        self.assertGreater(len(posts), 0)
        self.assertIn('title', posts[0])
        self.assertIn('platform', posts[0])
```

### 集成测试

```python
def test_full_pipeline():
    """测试完整流程"""
    monitor = TrendMonitor('config.yaml')
    result = monitor.run()
    
    assert 'keywords' in result
    assert len(result['keywords']) > 0
    assert 'stats' in result
```

---

这些细节补充可以帮助你更好地实现和维护这个监控工具。





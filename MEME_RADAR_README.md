# 🎯 梗雷达系统 (Meme Radar System)

自动捕捉网络新梗的完整解决方案，快人一步发现流行趋势。

## ✨ 核心功能

### 1. 关键词追踪（自动抓词）

自动识别新梗特征：
- **后缀模式**：`-ify` (kirkify), `-core` (kidcore, weirdcore), `-posting` (shitposting), `-pilled` (redpilled)
- **AI 相关词**：deepfake, face swap, AI generated
- **Meme 指标**：viral, trending, challenge

### 2. Social Listening（社交监听）

监控平台（按速度排序）：
1. **X (Twitter)** - 速度最快，梗源地
2. **TikTok** - 爆流量
3. **Reddit** - 梗文化深井
4. **YouTube** - meme channels
5. **Google Trends** - 监测热度
6. **KnowYourMeme** - 验证 + 整理
7. **Discord** - 梗孵化地（需 Bot Token）

### 3. LLM 参与筛选（AI 做新梗检测）

使用 LLM（OpenAI/Claude）进行：
- **Meme 检测**：判断是否可能是新梗
- **分类**：political / ai / image / video / language / culture
- **标注**：语言爆发点、流行速度、病毒传播潜力

### 4. 每日自动生成 "每日新梗榜单"

- 今日新词
- 爆发速度
- 来源平台
- 初步语义推断
- 病毒传播分数

## 🚀 快速开始

### 1. 配置

编辑 `config.yaml`：

```yaml
# 启用监控平台
platforms:
  reddit:
    enabled: true
  tiktok:
    enabled: true
  twitter:
    enabled: true
  knowyourmeme:
    enabled: true

# LLM 配置（可选，但推荐）
llm:
  api_key: "sk-..."  # OpenAI API Key
  provider: "openai"
```

### 2. 运行扫描

```bash
# 运行一次扫描
python3 meme_radar_cli.py --once

# 查看每日榜单
python3 meme_radar_cli.py --chart

# 定时运行（每6小时）
python3 meme_radar_cli.py
```

### 3. Web 界面

```bash
cd web
npm run dev
```

访问：
- 首页：`http://localhost:3000`
- 新梗榜单：`http://localhost:3000/memes`

## 📊 功能详解

### 关键词模式识别

系统自动检测以下模式：

```python
# 后缀模式
-ify: kirkify, skibidi-ify
-core: kidcore, weirdcore, normcore
-posting: shitposting, coreposting
-pilled: redpilled, bluepilled
-maxxing: looksmaxxing
-cel: incel, volcel

# AI 相关
deepfake, face swap, AI generated, midjourney, stable diffusion

# Meme 指标
viral, trending, meme, challenge, dance, sound
```

### 病毒传播分数计算

综合以下因素：
- **频率分数**：每小时出现次数
- **平台多样性**：出现在多个平台
- **增长率**：增长速度

公式：
```
virality_score = frequency_score * 0.4 + platform_score * 0.3 + growth_score * 0.3
```

### LLM 分类

如果配置了 OpenAI API：

```python
{
  "is_meme": true,
  "category": "political",
  "confidence": 0.85,
  "description": "政治梗，源于...",
  "language_breakout": true,
  "virality_potential": "high"
}
```

如果未配置 LLM，使用规则-based 分类。

## 🎨 Web 界面功能

### 每日新梗榜单页面

- **排序选项**：
  - 病毒传播分数
  - 出现次数
  - 检测时间

- **分类过滤**：
  - political
  - ai
  - image
  - video
  - language
  - culture

- **显示信息**：
  - 新梗词/短语
  - 病毒传播分数
  - 出现次数
  - 类别和置信度
  - 来源平台
  - 语言爆发点标记
  - AI 生成的描述

## 📈 数据格式

`data/meme_radar.json`:

```json
{
  "memes": [
    {
      "term": "kirkify",
      "type": "word",
      "occurrences": 150,
      "virality_score": 0.85,
      "category": "culture",
      "is_meme": true,
      "confidence": 0.9,
      "description": "AI 生成的描述...",
      "language_breakout": true,
      "virality_potential": "high",
      "platforms": ["twitter", "tiktok", "reddit"],
      "detected_at": "2024-01-01T12:00:00Z",
      "last_updated": "2024-01-01T12:00:00Z"
    }
  ],
  "last_updated": "2024-01-01T12:00:00Z"
}
```

## 🔧 高级配置

### 自定义检测模式

编辑 `src/meme_detector.py`，添加新的模式：

```python
self.patterns = {
    'suffixes': [
        r'\w+ify\b',
        r'\w+core\b',
        # 添加新模式
        r'\w+maxxing\b',
    ],
}
```

### 调整病毒传播分数权重

编辑 `src/meme_detector.py`：

```python
virality_score = (
    frequency_score * 0.4 +  # 调整权重
    platform_score * 0.3 +
    growth_score * 0.3
)
```

## 🎯 使用场景

### 1. 内容创作者

- 发现最新流行梗
- 及时跟进热点
- 创作相关内容

### 2. 工具站运营

- 自动更新"今日新梗"页面
- 提供实时梗追踪服务
- 生成梗词典

### 3. 市场研究

- 监测品牌相关梗
- 分析流行趋势
- 预测病毒传播

## 📝 注意事项

1. **LLM API 成本**：如果使用 OpenAI API，注意 API 调用成本
2. **数据源稳定性**：某些平台可能有反爬虫机制
3. **误报率**：规则-based 分类可能有误报，建议使用 LLM

## 🚀 部署建议

### 定时任务

```bash
# 每6小时运行一次
0 */6 * * * cd /path/to/trends && python3 meme_radar_cli.py --once
```

### Web 界面部署

部署到 Vercel 或其他平台，启用 ISR（增量静态再生）。

## 📚 相关文档

- `README.md` - 主文档
- `ROBLOX_MONITOR_README.md` - Roblox 监控文档
- `CONFIG_GUIDE.md` - 配置指南

---

**目标**：快人一步发现新梗，打造最稳定的"梗雷达系统" 🎯




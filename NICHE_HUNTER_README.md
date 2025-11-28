# 🎯 Google Trends 选品机器人

基于 PRD 实现的自动化选品系统，每日自动抓取 Google Trends 飙升关键词，AI 分析后推送到飞书多维表格。

## ✨ 核心功能

### 1. 基于词根抓取
- 支持 20-30 个词根配置
- 自动抓取每个词根的 Rising Queries（飙升查询）
- 智能去重（30 天内已出现的关键词）

### 2. AI 智能分析
- 判断工具属性强度（1-5 分）
- 分析用户意图
- 提供 MVP 建议
- 支持 OpenAI 和 Gemini API

### 3. 飞书多维表格集成
- 自动写入选品机会
- 词根配置管理
- 状态跟踪（待看/待开发/废弃）

### 4. 飞书机器人通知
- 每日选品日报
- 自动推送新机会

## 🚀 快速开始

### 1. 配置飞书多维表格

#### 创建多维表格

1. 登录飞书，创建新的多维表格
2. 创建两张表：

**表1：词根配置表 (Config)**
- 字段：词根（文本）、启用状态（单选：启用/停用）

**表2：选品机会表 (Opportunities)**
- 字段：
  - 关键词（文本）
  - 来源词根（文本）
  - 飙升幅度（数字）
  - 工具属性（单选：⭐⭐⭐⭐⭐/⭐⭐⭐⭐/⭐⭐⭐/⭐⭐/⭐）
  - 用户意图（多行文本）
  - MVP建议（多行文本）
  - 发现日期（日期）
  - 状态（单选：🆕 待看/🚀 待开发/🗑️ 废弃）

#### 创建飞书自建应用

1. 访问 [飞书开放平台](https://open.feishu.cn/)
2. 创建自建应用
3. 获取 App ID 和 App Secret
4. 添加权限：
   - `bitable:app:read`（读取多维表格）
   - `bitable:app:edit`（编辑多维表格）

#### 获取 Base Token 和 Table ID

1. 打开多维表格，在 URL 中找到 `base_token`
2. 打开对应的表，在 URL 中找到 `table_id`

### 2. 配置系统

编辑 `config.yaml`：

```yaml
# Google Trends 选品机器人配置
niche_hunter:
  enabled: true
  hl: "en-US"
  tz: 360
  delay_min: 10
  delay_max: 20
  history_days: 30
  
  # AI 分析配置
  ai:
    provider: "openai"  # 或 "gemini"
    api_key: "sk-..."  # OpenAI 或 Gemini API Key
    model: "gpt-4o-mini"
  
  # 飞书多维表格配置
  feishu:
    app_id: "cli_xxxxx"
    app_secret: "xxxxx"
    base_token: "bascnxxxxx"
    config_table_id: "tblxxxxx"  # 词根配置表
    opportunities_table_id: "tblxxxxx"  # 选品机会表
  
  # 词根列表（如果不用飞书管理，可以在这里配置）
  seed_words:
    - "AI Generator"
    - "Image Converter"
    - "Text Formatter"
  
  # 定时任务
  scheduler:
    run_time: "08:00"  # 每天运行时间

# 飞书通知配置
notifications:
  feishu:
    enabled: true
    webhook_url: "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxx"
```

### 3. 运行

#### 命令行

```bash
# 运行一次
python3 niche_hunter_cli.py --once

# 定时运行（每天 8:00）
python3 niche_hunter_cli.py
```

#### Web 界面

```bash
cd web
npm run dev
```

访问：`http://localhost:3000/niche`

## 📊 工作流程

```
1. 读取词根配置（飞书多维表格或配置文件）
   ↓
2. 遍历每个词根，抓取 Google Trends 飙升关键词
   ↓
3. 去重（过滤 30 天内已出现的关键词）
   ↓
4. AI 分析每个关键词
   - 判断是否适合做工具
   - 评分（1-5）
   - 分析用户意图
   - 提供 MVP 建议
   ↓
5. 过滤（只保留分数 >= 3 的机会）
   ↓
6. 写入飞书多维表格
   ↓
7. 发送飞书通知
   ↓
8. 保存到本地文件（用于 Web 界面展示）
```

## 🎨 Web 界面功能

### 选品机会页面 (`/niche`)

- **立即扫描**：手动触发选品流程
- **状态筛选**：按状态查看机会
- **词根展示**：显示启用的词根
- **机会列表**：
  - 关键词
  - 来源词根
  - 飙升幅度
  - 工具属性评分
  - 用户意图
  - MVP 建议

## 🔧 AI 分析 Prompt

系统使用以下 Prompt 分析关键词：

```
我是一个独立开发者，正在寻找微型工具站（Micro-SaaS）的建站机会。

我会给你一个从 Google Trends 抓取到的【飙升关键词】：{keyword}
来源词根：{seed_word}

请帮我分析这个词，并以 JSON 格式返回以下信息：

{
  "is_tool": true/false,  // 用户搜这个词是想找一个软件/在线工具吗？
  "score": 1-5,  // 作为独立开发者的开发推荐指数
  "intent": "一句话描述用户搜索意图",
  "mvp_idea": "如果适合开发，请用一句话描述 MVP 功能；如果不适合，留空"
}
```

## 📝 数据结构

### 飞书多维表格字段映射

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 关键词 | 文本 | 抓取到的关键词 |
| 来源词根 | 文本 | 哪个词根搜出来的 |
| 飙升幅度 | 数字 | Google Trends 增长率 |
| 工具属性 | 单选 | ⭐⭐⭐⭐⭐ (强) / ⭐ (弱) |
| 用户意图 | 多行文本 | AI 分析的用户意图 |
| MVP建议 | 多行文本 | AI 给出的 MVP 建议 |
| 发现日期 | 日期 | 脚本运行日期 |
| 状态 | 单选 | 🆕 待看 / 🚀 待开发 / 🗑️ 废弃 |

## ⚠️ 注意事项

### 1. Google Trends 频率限制

- 每次请求间隔 10-20 秒（随机）
- 如果遇到 429 错误，自动等待 5 分钟重试
- 建议每天只运行一次

### 2. AI API 成本

- OpenAI gpt-4o-mini：约 $0.15/1M tokens
- Gemini：免费额度充足
- 建议使用 gpt-4o-mini 或 Gemini

### 3. 飞书 API 限制

- 访问令牌有效期 2 小时（自动刷新）
- API 调用频率限制：根据飞书开放平台规则

## 🚀 部署建议

### 本地运行

```bash
# 使用 cron 定时运行
0 8 * * * cd /path/to/trends && /path/to/python3 niche_hunter_cli.py --once
```

### GitHub Actions（免费）

创建 `.github/workflows/niche-hunter.yml`：

```yaml
name: Niche Hunter

on:
  schedule:
    - cron: '0 0 * * *'  # 每天 UTC 0:00（北京时间 8:00）
  workflow_dispatch:  # 手动触发

jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - run: pip install -r requirements.txt
      - run: python3 niche_hunter_cli.py --once
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

## 📚 相关文档

- `README.md` - 主文档
- `MEME_RADAR_README.md` - 梗雷达系统
- `ROBLOX_MONITOR_README.md` - Roblox 监控

---

**目标**：自动化选品，发现下一个 Micro-SaaS 机会 🚀



# 🎯 功能总览

## 已实现的功能

### 1. ✅ 新词监控工具（基础版）
- Reddit 监控
- YouTube 监控
- TikTok 监控
- Twitter 监控
- NLP 关键词提取
- 多平台通知

### 2. ✅ Roblox 游戏监控
- Rolimons 游戏数据监控
- TikTok Roblox 内容监控
- Google Trends 监控
- 游戏识别和合并
- Web 界面管理

### 3. ✅ 梗雷达系统（Meme Radar）
- **关键词模式识别**
  - 后缀检测：-ify, -core, -posting, -pilled, -maxxing, -cel
  - AI 相关词检测
  - Meme 指标识别
  
- **社交监听扩展**
  - X (Twitter) - 最快
  - TikTok - 爆流量
  - Reddit - 梗文化深井
  - YouTube - meme channels
  - Google Trends - 热度监测
  - KnowYourMeme - 验证整理
  - Discord - 梗孵化地（需 Bot）

- **LLM 智能分类**
  - OpenAI API 集成
  - Meme 检测和分类
  - 语义推断
  - 病毒传播潜力评估

- **每日新梗榜单**
  - 自动生成榜单
  - 病毒传播分数
  - 爆发速度分析
  - 来源平台追踪
  - Web 界面展示

## 🎨 Web 界面功能

### 首页
- 监控控制面板
- 游戏列表
- 快速链接到新梗榜单

### 新梗榜单页面 (`/memes`)
- 实时新梗展示
- 排序和过滤
- 病毒传播分数
- 分类和置信度
- 来源平台
- 语言爆发点标记

### 配置页面 (`/settings`)
- 监控条件配置
- 平台启用/禁用
- 关键词管理
- 阈值调整

### 游戏详情页 (`/games/[slug]`)
- 游戏信息
- Codes 管理
- 相关链接

## 📊 数据流程

```
1. 多平台监控
   ↓
2. 文本提取
   ↓
3. 关键词模式识别
   ↓
4. LLM 分类（可选）
   ↓
5. 病毒传播分数计算
   ↓
6. 数据保存
   ↓
7. Web 界面展示（ISR 自动更新）
```

## 🔧 技术栈

### 后端
- Python 3.8+
- BeautifulSoup（HTML 解析）
- Playwright/Selenium（浏览器自动化）
- pytrends（Google Trends）
- OpenAI API（可选，LLM 分类）

### 前端
- Next.js 14
- TypeScript
- Tailwind CSS
- ISR（增量静态再生）

## 🚀 快速开始

### 1. 基础监控
```bash
./run_monitor.sh --once
```

### 2. Roblox 游戏监控
```bash
python3 roblox_monitor_cli.py --once
```

### 3. 梗雷达扫描
```bash
python3 meme_radar_cli.py --once
```

### 4. Web 界面
```bash
cd web
npm run dev
```

## 📝 配置文件

所有配置在 `config.yaml`：

```yaml
# 平台监控
platforms:
  reddit: {...}
  tiktok: {...}
  knowyourmeme: {...}

# LLM 配置（可选）
llm:
  api_key: "sk-..."
  provider: "openai"
```

## 🎯 使用场景

1. **内容创作者**：发现最新流行梗
2. **工具站运营**：自动更新"今日新梗"页面
3. **市场研究**：监测品牌相关梗和趋势
4. **游戏运营**：监控 Roblox 游戏趋势

## 📚 文档

- `README.md` - 主文档
- `ROBLOX_MONITOR_README.md` - Roblox 监控
- `MEME_RADAR_README.md` - 梗雷达系统
- `CONFIG_GUIDE.md` - 配置指南
- `WEB_START.md` - Web 界面启动

---

**完整解决方案**：从新词监控到梗雷达，一站式流行趋势捕捉系统 🚀




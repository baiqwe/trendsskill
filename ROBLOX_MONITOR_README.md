# Roblox 游戏监控系统

完整的 Roblox 游戏趋势监控解决方案，包含 Python 后端监控和 Next.js Web 界面。

## 🎯 核心功能

### 1. 多平台监控
- **Rolimons**：监控游戏在线人数和增长率
- **TikTok**：监控 Roblox 相关内容
- **Google Trends**：监控搜索趋势

### 2. 智能识别
- 自动识别潜在热门游戏
- 基于增长率而非总量
- 关键词过滤（Brainrot、RNG、Tycoon 等）

### 3. Web 界面
- 实时监控面板
- 游戏列表和详情
- 快速添加 Codes
- ISR 支持（60秒自动更新）

## 🚀 快速开始

### 1. 配置监控

编辑 `config.yaml`，启用 Roblox 监控：

```yaml
platforms:
  rolimons:
    enabled: true
    min_growth_rate: 5.0  # 500% 增长率
    min_players: 100
  
  tiktok_roblox:
    enabled: true
    search_keywords:
      - roblox codes
      - roblox new game
  
  google_trends:
    enabled: true
    base_keywords:
      - roblox codes
```

### 2. 运行监控

**方式1：使用启动脚本（推荐）**
```bash
# 运行一次
./run_monitor.sh --once

# 定时运行（每6小时）
./run_monitor.sh
```

**方式2：直接使用 python3**
```bash
# 运行一次
python3 roblox_monitor_cli.py --once

# 定时运行（每6小时）
python3 roblox_monitor_cli.py
```

**方式3：激活虚拟环境后使用**
```bash
# 激活虚拟环境
source venv/bin/activate

# 运行一次
python roblox_monitor_cli.py --once
```

### 3. 启动 Web 界面

```bash
cd web
npm install
npm run dev
```

访问 http://localhost:3000

## 📊 工作流程

```
1. Python 监控脚本运行
   ↓
2. 从 Rolimons/TikTok/Google Trends 抓取数据
   ↓
3. 识别潜在热门游戏
   ↓
4. 保存到 data/roblox_games.json
   ↓
5. Next.js 读取 JSON 文件
   ↓
6. ISR 每60秒自动更新页面
```

## 🔧 CLI 工具使用

### 添加游戏 Codes

```bash
# 方式1: 通过 Web 界面（推荐）
# 访问游戏详情页，使用表单添加

# 方式2: 直接编辑 JSON 文件
vim data/roblox_games.json
# 添加 codes 字段
```

### 手动触发监控

```bash
# 命令行（方式1：使用启动脚本）
./run_monitor.sh --once

# 命令行（方式2：直接使用 python3）
python3 roblox_monitor_cli.py --once

# Web 界面
点击"立即监控"按钮
```

## 📁 数据格式

`data/roblox_games.json`:

```json
{
  "games": [
    {
      "name": "Find The Brainrot",
      "slug": "find-the-brainrot",
      "trend_score": 0.85,
      "players": 5000,
      "change_24h": 5.2,
      "sources": ["rolimons", "tiktok_roblox"],
      "codes": ["CODE1", "CODE2"],
      "urls": ["https://www.roblox.com/games/..."],
      "detected_at": "2024-01-01T12:00:00Z",
      "last_updated": "2024-01-01T12:00:00Z"
    }
  ],
  "last_updated": "2024-01-01T12:00:00Z"
}
```

## 🎨 Web 界面功能

### 首页
- 监控控制面板
- 游戏列表（支持排序）
- 实时刷新

### 游戏详情页
- 游戏信息展示
- Codes 列表
- 添加 Codes 表单
- 相关链接

## ⚡ ISR 优势

使用 Next.js ISR（增量静态再生）：

- ✅ **SEO 友好**：静态页面，搜索引擎友好
- ✅ **快速更新**：60秒自动更新，无需重新构建
- ✅ **高性能**：CDN 缓存，全球加速
- ✅ **零维护**：自动处理更新

## 🔄 自动化流程

### 方案1：定时任务（推荐）

```bash
# 使用 cron
0 */6 * * * cd /path/to/trends && python roblox_monitor_cli.py --once
```

### 方案2：Webhook 触发

```bash
# 设置 GitHub Actions 或 Webhook
# 当检测到新游戏时，自动触发监控
```

### 方案3：持续运行

```bash
# 后台运行监控脚本
nohup python roblox_monitor_cli.py &
```

## 📈 监控策略

### 1. 关注增长率而非总量
- 新游戏从 0 → 2000 人在线 = 高潜力
- 老游戏 10000 → 12000 人在线 = 低潜力

### 2. 关键词过滤
- Brainrot、RNG、Tycoon 等类型
- "Find The"、"Obtain" 等模式

### 3. 多源验证
- 多个平台同时出现 = 高可信度
- 单一平台 = 需要验证

## 🛠️ 技术栈

### 后端
- Python 3.8+
- BeautifulSoup（HTML 解析）
- Playwright（浏览器自动化）
- pytrends（Google Trends）

### 前端
- Next.js 14
- TypeScript
- Tailwind CSS
- ISR（增量静态再生）

## 📝 注意事项

1. **Rolimons 抓取**：页面结构可能变化，需要定期更新选择器
2. **TikTok 监控**：反爬虫机制强，建议使用代理
3. **Google Trends**：有速率限制，不要过于频繁请求
4. **数据文件**：确保 Web 服务器有读取权限

## 🚀 部署建议

### Python 监控脚本
- 使用 VPS 或云服务器
- 设置定时任务（cron）
- 配置日志和监控

### Next.js Web 界面
- 部署到 Vercel（推荐）
- 或自托管（Docker）
- 配置环境变量

## 📞 支持

如有问题，请查看：
- `README.md` - 主文档
- `web/README.md` - Web 界面文档
- `FEASIBILITY_ANALYSIS.md` - 可行性分析

---

**目标**：快于大站，敏捷于同行 🚀


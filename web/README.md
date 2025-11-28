# Roblox Trends Monitor - Web 界面

Next.js 14 构建的 Web 监控界面，支持 ISR（增量静态再生）实现快速更新。

## 功能特性

- ✅ **实时监控面板**：查看监控状态，手动触发监控
- ✅ **游戏列表**：展示发现的游戏，支持排序和筛选
- ✅ **游戏详情页**：查看游戏信息，添加 Codes
- ✅ **ISR 支持**：60秒自动更新，无需重新构建
- ✅ **响应式设计**：支持移动端和桌面端

## 快速开始

### 1. 安装依赖

```bash
cd web
npm install
```

### 2. 开发模式

```bash
npm run dev
```

访问 http://localhost:3000

### 3. 构建生产版本

```bash
npm run build
npm start
```

## 项目结构

```
web/
├── app/
│   ├── api/
│   │   ├── games/
│   │   │   ├── route.ts          # 获取游戏列表 API
│   │   │   └── add-codes/
│   │   │       └── route.ts      # 添加 Codes API
│   │   └── monitor/
│   │       └── trigger/
│   │           └── route.ts      # 触发监控 API
│   ├── games/
│   │   └── [slug]/
│   │       └── page.tsx          # 游戏详情页（ISR）
│   ├── layout.tsx                # 根布局
│   ├── page.tsx                  # 首页
│   └── globals.css               # 全局样式
├── components/
│   ├── MonitorDashboard.tsx      # 监控控制面板
│   ├── GamesList.tsx             # 游戏列表
│   └── AddGameForm.tsx           # 添加 Codes 表单
└── package.json
```

## ISR 配置

游戏详情页使用 ISR（增量静态再生）：

```typescript
// app/games/[slug]/page.tsx
export const revalidate = 60  // 每60秒重新验证
```

这意味着：
- 页面是静态生成的（SEO 友好）
- 每60秒自动检查数据更新
- 无需重新构建整个网站
- 更新速度 = 秒级

## API 接口

### GET /api/games
获取游戏列表

响应：
```json
{
  "success": true,
  "games": [...],
  "last_updated": "2024-01-01T12:00:00Z"
}
```

### POST /api/monitor/trigger
触发监控任务

响应：
```json
{
  "success": true,
  "message": "监控任务已启动"
}
```

### POST /api/games/add-codes
添加游戏 Codes

请求体：
```json
{
  "slug": "find-the-brainrot",
  "codes": ["CODE1", "CODE2", "SECRET77"]
}
```

响应：
```json
{
  "success": true,
  "message": "Codes 添加成功"
}
```

## 数据文件

游戏数据存储在 `../data/roblox_games.json`，由 Python 监控脚本生成。

格式：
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
      "urls": ["https://..."],
      "detected_at": "2024-01-01T12:00:00Z",
      "last_updated": "2024-01-01T12:00:00Z"
    }
  ],
  "last_updated": "2024-01-01T12:00:00Z"
}
```

## 部署

### Vercel（推荐）

1. 连接 GitHub 仓库
2. 设置构建命令：`cd web && npm install && npm run build`
3. 设置输出目录：`web/.next`
4. 环境变量：无需（使用文件系统）

### 自托管

```bash
cd web
npm run build
npm start
```

## 注意事项

1. **数据文件路径**：确保 `../data/roblox_games.json` 路径正确
2. **Python 脚本**：监控触发需要 Python 环境
3. **文件权限**：确保 Web 服务器有读取数据文件的权限





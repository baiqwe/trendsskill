# Web 界面启动指南

## 🚀 快速启动

### 方式1：使用启动脚本（推荐）

```bash
cd web
./start.sh
```

脚本会自动：
- 检查 Node.js 环境
- 安装依赖（如果未安装）
- 启动开发服务器

### 方式2：手动启动

```bash
# 1. 进入 web 目录
cd web

# 2. 安装依赖（首次运行）
npm install

# 3. 启动开发服务器
npm run dev
```

## 🌐 访问地址

启动后，在浏览器中访问：

```
http://localhost:3000
```

## 📋 功能说明

### 首页
- **监控控制面板**：查看监控状态，手动触发监控
- **游戏列表**：展示发现的游戏，支持排序
- **实时刷新**：自动更新数据

### 游戏详情页
- 访问：`http://localhost:3000/games/[游戏slug]`
- 功能：
  - 查看游戏详细信息
  - 查看/添加 Codes
  - 查看相关链接

## ⚠️ 前置条件

### 1. 安装 Node.js

检查是否已安装：
```bash
node --version
npm --version
```

如果未安装，请访问：https://nodejs.org/

### 2. 生成数据文件

首次使用前，需要先运行监控脚本生成数据：

```bash
# 在项目根目录
./run_monitor.sh --once
```

这会生成 `data/roblox_games.json` 文件，Web 界面会读取这个文件。

### 3. 配置文件

确保 `config.yaml` 已配置（至少启用一个监控平台）。

## 🔧 常见问题

### 问题1：端口被占用

如果 3000 端口被占用，Next.js 会自动使用下一个可用端口（如 3001）。

### 问题2：数据文件不存在

如果看到"暂无游戏数据"，请先运行监控：

```bash
# 在项目根目录
./run_monitor.sh --once
```

### 问题3：依赖安装失败

```bash
# 清除缓存重试
cd web
rm -rf node_modules package-lock.json
npm install
```

### 问题4：TypeScript 错误

如果遇到 TypeScript 类型错误，可以暂时忽略（不影响运行），或运行：

```bash
cd web
npm install --save-dev @types/node @types/react @types/react-dom
```

## 📊 开发模式 vs 生产模式

### 开发模式（当前）

```bash
npm run dev
```

- 热重载
- 开发工具
- 详细错误信息

### 生产模式

```bash
# 构建
npm run build

# 启动
npm start
```

- 优化后的代码
- 更好的性能
- 适合部署

## 🎯 使用流程

1. **启动监控**（生成数据）
   ```bash
   ./run_monitor.sh --once
   ```

2. **启动 Web 界面**
   ```bash
   cd web
   ./start.sh
   ```

3. **访问界面**
   - 打开浏览器：http://localhost:3000
   - 查看游戏列表
   - 点击"立即监控"触发新的监控任务
   - 点击游戏查看详情并添加 Codes

## 🔄 数据更新

Web 界面使用 ISR（增量静态再生），每 60 秒自动检查数据更新，无需手动刷新。

如果需要立即更新：
- 点击"刷新"按钮
- 或触发新的监控任务

## 📝 下一步

- 查看 `web/README.md` 了解更多技术细节
- 查看 `ROBLOX_MONITOR_README.md` 了解完整功能





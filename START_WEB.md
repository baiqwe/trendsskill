# 🚀 启动 Web 界面

## 快速启动（推荐）

```bash
cd web
npm run dev
```

然后打开浏览器访问：**http://localhost:3000**

## 如果遇到问题

### 1. 端口被占用

如果看到 `Port 3000 is already in use`：

```bash
# 停止占用端口的进程
lsof -ti:3000 | xargs kill

# 或者使用其他端口
PORT=3001 npm run dev
```

### 2. 依赖未安装

```bash
cd web
npm install
npm run dev
```

### 3. 使用启动脚本

```bash
cd web
./start_web.sh
```

## 验证启动成功

启动后应该看到：

```
  ▲ Next.js 14.0.4
  - Local:        http://localhost:3000
  ✓ Ready in 2.3s
```

然后在浏览器访问 `http://localhost:3000` 即可。

## 可用的页面

- **首页**: http://localhost:3000
- **选品机器人**: http://localhost:3000/niche
- **词根管理**: http://localhost:3000/niche/seed-words
- **新梗榜单**: http://localhost:3000/memes
- **配置页面**: http://localhost:3000/settings

---

**如果还有问题，请查看 `WEB_TROUBLESHOOTING.md`**



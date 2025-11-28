# Web 界面故障排查

## 🔍 页面打不开的常见原因

### 1. Web 服务器未启动

**检查方法：**
```bash
# 检查是否有 Node.js 进程在运行
ps aux | grep "next dev"
```

**解决方法：**
```bash
cd web
npm run dev
```

### 2. 端口被占用

**检查方法：**
```bash
# 检查 3000 端口是否被占用
lsof -i :3000
```

**解决方法：**
- 停止占用端口的进程
- 或修改 Next.js 端口：`PORT=3001 npm run dev`

### 3. 依赖未安装

**检查方法：**
```bash
cd web
ls node_modules
```

**解决方法：**
```bash
cd web
npm install
```

### 4. 配置文件问题

**检查方法：**
```bash
ls config.yaml
```

**解决方法：**
```bash
cp config.example.yaml config.yaml
```

## 🚀 快速启动步骤

### 方法1：使用启动脚本（推荐）

```bash
cd web
./start_web.sh
```

### 方法2：手动启动

```bash
# 1. 进入 web 目录
cd web

# 2. 安装依赖（首次运行）
npm install

# 3. 启动服务器
npm run dev
```

### 方法3：检查并修复

```bash
# 完整检查流程
cd web

# 检查 Node.js
node --version

# 检查依赖
if [ ! -d "node_modules" ]; then
  npm install
fi

# 启动服务器
npm run dev
```

## 🔧 常见错误

### 错误1：`Cannot find module 'next'`

**原因：** 依赖未安装

**解决：**
```bash
cd web
npm install
```

### 错误2：`Port 3000 is already in use`

**原因：** 端口被占用

**解决：**
```bash
# 方法1：停止占用端口的进程
lsof -ti:3000 | xargs kill

# 方法2：使用其他端口
PORT=3001 npm run dev
```

### 错误3：`EADDRINUSE: address already in use`

**原因：** 端口被占用

**解决：** 同上

### 错误4：页面显示 404 或空白

**原因：** 路由问题或构建问题

**解决：**
```bash
cd web
# 清理缓存
rm -rf .next
# 重新启动
npm run dev
```

### 错误5：`Module not found`

**原因：** 依赖缺失或路径错误

**解决：**
```bash
cd web
npm install
# 如果还有问题，删除 node_modules 重新安装
rm -rf node_modules package-lock.json
npm install
```

## 📝 检查清单

启动前请确认：

- [ ] Node.js 已安装：`node --version`
- [ ] npm 已安装：`npm --version`
- [ ] 依赖已安装：`ls web/node_modules`
- [ ] 配置文件存在：`ls config.yaml`
- [ ] 端口未被占用：`lsof -i :3000`

## 🎯 验证启动成功

启动后应该看到：

```
  ▲ Next.js 14.0.4
  - Local:        http://localhost:3000
  - ready started server on 0.0.0.0:3000
```

然后在浏览器访问 `http://localhost:3000` 应该能看到页面。

## 🔍 调试技巧

### 1. 查看详细日志

```bash
cd web
npm run dev
# 查看终端输出的错误信息
```

### 2. 检查浏览器控制台

- 按 F12 打开开发者工具
- 查看 Console 标签的错误信息
- 查看 Network 标签的请求状态

### 3. 检查服务器日志

查看运行 `npm run dev` 的终端输出，通常会有详细的错误信息。

## 🆘 如果仍然无法解决

1. **检查 Node.js 版本**
   ```bash
   node --version
   # 需要 Node.js 18+ 或 20+
   ```

2. **重新安装依赖**
   ```bash
   cd web
   rm -rf node_modules package-lock.json
   npm install
   ```

3. **检查文件权限**
   ```bash
   ls -la web/
   ```

4. **查看完整错误信息**
   - 浏览器控制台（F12）
   - 服务器终端输出

---

**如果还有问题，请提供具体的错误信息！**



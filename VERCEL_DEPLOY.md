# Vercel 部署指南

## ⚠️ 重要说明

这个项目包含 **Python 后端脚本**，而 Vercel 是 **纯 Node.js 环境**，无法直接运行 Python 脚本。

## 🎯 部署方案

### 方案1：只部署 Web 前端（推荐）

Vercel 只部署 Next.js Web 界面，Python 脚本在本地或服务器运行。

**步骤：**

1. **在 Vercel 中导入项目**
   - 选择 `web` 目录作为项目根目录
   - 或者使用根目录，但设置 `Root Directory` 为 `web`

2. **环境变量配置**
   - 在 Vercel 项目设置中添加环境变量（如果需要）

3. **构建配置**
   - Framework Preset: Next.js
   - Build Command: `npm run build`
   - Output Directory: `.next`

### 方案2：使用 Vercel Serverless Functions（Python 支持有限）

Vercel 支持 Python Serverless Functions，但需要特殊配置。

**限制：**
- Python 函数有执行时间限制
- 无法使用虚拟环境
- 依赖安装可能有问题

## 📝 部署步骤

### 1. 在 Vercel 中创建项目

1. 登录 [Vercel](https://vercel.com)
2. 点击 "Add New Project"
3. 导入 GitHub 仓库 `baiqwe/trends`
4. **重要：设置 Root Directory 为 `web`**

### 2. 配置项目设置

**Root Directory:** `web`

**Build Settings:**
- Framework Preset: Next.js
- Build Command: `npm run build`（自动检测）
- Output Directory: `.next`（自动检测）
- Install Command: `npm install`（自动检测）

### 3. 环境变量（如果需要）

在 Vercel 项目设置 → Environment Variables 中添加：
- `NODE_ENV=production`

### 4. 部署

点击 "Deploy" 按钮

## 🔧 常见问题

### 问题1：DEPLOYMENT_NOT_FOUND

**原因：**
- 项目根目录设置错误
- 部署配置不正确

**解决：**
1. 确保 Root Directory 设置为 `web`
2. 检查 `vercel.json` 配置
3. 重新部署

### 问题2：Python 脚本无法运行

**原因：**
- Vercel 是 Node.js 环境，无法运行 Python

**解决：**
- Python 脚本需要在本地或服务器运行
- Web 界面通过 API 调用本地 Python 脚本
- 或者使用 Vercel Serverless Functions（需要重构）

### 问题3：API 路由 404

**原因：**
- API 路由路径不正确
- 缺少 `vercel.json` 配置

**解决：**
- 确保 API 路由在 `web/app/api/` 目录下
- 检查 `vercel.json` 的 rewrites 配置

### 问题4：构建失败

**原因：**
- 依赖安装失败
- TypeScript 错误
- 缺少环境变量

**解决：**
1. 检查构建日志
2. 确保所有依赖在 `package.json` 中
3. 修复 TypeScript 错误
4. 添加必要的环境变量

## 🚀 推荐架构

```
┌─────────────────┐
│   Vercel (Web)  │  ← Next.js 前端
└────────┬────────┘
         │ API 调用
         ↓
┌─────────────────┐
│ 本地/服务器     │  ← Python 脚本运行
│ Python 后端     │
└─────────────────┘
```

**工作流程：**
1. 用户在 Vercel 部署的 Web 界面操作
2. Web 界面通过 API 调用本地 Python 脚本
3. Python 脚本处理数据并返回结果

## 📋 检查清单

部署前检查：

- [ ] Root Directory 设置为 `web`
- [ ] `package.json` 中有正确的构建脚本
- [ ] `next.config.js` 配置正确
- [ ] 所有 API 路由在 `web/app/api/` 下
- [ ] 环境变量已配置（如果需要）
- [ ] `.gitignore` 正确配置

## 🔗 相关文档

- [Vercel 部署 Next.js](https://vercel.com/docs/frameworks/nextjs)
- [Vercel 环境变量](https://vercel.com/docs/environment-variables)
- [Vercel 错误排查](https://vercel.com/docs/errors)

---

**注意：Python 脚本需要在本地或服务器运行，Vercel 只部署 Web 前端！**


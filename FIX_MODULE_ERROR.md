# 🔧 修复 ModuleNotFoundError

## ✅ 问题已修复

所有 API 路由现在会自动检测并使用虚拟环境的 Python，解决了 `ModuleNotFoundError: No module named 'loguru'` 的问题。

## 🔍 问题原因

Web API 路由执行 Python 脚本时使用的是系统 Python（`/usr/bin/python3`），而不是虚拟环境中的 Python，导致找不到已安装的依赖包。

## ✅ 解决方案

已更新所有 API 路由：
- `web/app/api/games/route.ts`
- `web/app/api/memes/route.ts`
- `web/app/api/memes/scan/route.ts`
- `web/app/api/monitor/trigger/route.ts`

现在这些路由会：
1. **自动检测虚拟环境**：优先使用 `venv/bin/python3`
2. **设置正确的 PATH**：确保能找到虚拟环境中的包
3. **Fallback 机制**：如果虚拟环境不存在，使用系统 Python

## 🧪 验证修复

### 方法1：重启 Web 服务器

```bash
# 停止当前服务器（Ctrl+C）
# 重新启动
cd web
npm run dev
```

### 方法2：检查虚拟环境

```bash
# 确认虚拟环境存在
ls venv/bin/python3

# 确认 loguru 已安装
venv/bin/python3 -c "import loguru; print('OK')"
```

### 方法3：测试 API

访问 `http://localhost:3000/memes` 并点击"立即扫描"，应该不再报错。

## 📝 如果仍然有问题

### 1. 确保依赖已安装

```bash
# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 检查 Python 路径

```bash
# 查看虚拟环境 Python 路径
which python3  # 应该在 venv/bin/python3

# 查看系统 Python 路径
/usr/bin/python3 --version
```

### 3. 手动测试脚本

```bash
# 使用虚拟环境 Python 测试
venv/bin/python3 meme_radar_cli.py --once
```

## 🎯 技术细节

修复后的代码会：

```typescript
// 检测虚拟环境
const venvPython = join(PROJECT_ROOT, 'venv', 'bin', 'python3')
let pythonCmd = 'python3'  // 默认

try {
  await access(venvPython)  // 检查文件是否存在
  pythonCmd = venvPython    // 使用虚拟环境 Python
} catch (e) {
  // 虚拟环境不存在，使用系统 Python
}

// 执行时设置正确的 PATH
await execAsync(`${pythonCmd} script.py`, {
  env: {
    ...process.env,
    PATH: `${venv/bin}:${process.env.PATH}`,  // 优先使用虚拟环境
  },
})
```

## ✅ 现在应该可以正常工作了

重启 Web 服务器后，再次点击查询按钮应该不会再出现 `ModuleNotFoundError` 错误。

---

**如果还有问题，请检查：**
1. 虚拟环境是否存在：`ls venv/bin/python3`
2. 依赖是否已安装：`venv/bin/python3 -c "import loguru"`
3. Web 服务器是否已重启




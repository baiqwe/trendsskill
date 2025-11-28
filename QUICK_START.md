# 快速启动指南

## 🚀 启动方式

### 方式1：使用启动脚本（最简单，推荐）

```bash
# 运行一次监控
./run_monitor.sh --once

# 定时运行
./run_monitor.sh
```

### 方式2：直接使用 python3

```bash
# 运行一次监控
python3 roblox_monitor_cli.py --once

# 定时运行
python3 roblox_monitor_cli.py
```

### 方式3：激活虚拟环境后使用

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行一次监控
python roblox_monitor_cli.py --once
```

## ⚠️ 常见问题

### 问题1：`python: command not found`

**解决方案**：使用 `python3` 而不是 `python`

```bash
# ❌ 错误
python roblox_monitor_cli.py --once

# ✅ 正确
python3 roblox_monitor_cli.py --once
# 或
./run_monitor.sh --once
```

### 问题2：模块导入错误

**解决方案**：确保已安装所有依赖

```bash
# 激活虚拟环境
source venv/bin/activate

# 安装/更新依赖
pip install -r requirements.txt
```

### 问题3：配置文件不存在

**解决方案**：复制示例配置文件

```bash
# 复制配置文件
cp config.example.yaml config.yaml

# 编辑配置（至少启用一个平台）
vim config.yaml
```

### 问题4：NumPy 版本警告

如果看到 NumPy 2.0 相关警告，可以降级：

```bash
source venv/bin/activate
pip install "numpy<2.0.0"
```

## 📝 检查清单

运行前请确认：

- [ ] 已创建 `config.yaml` 配置文件
- [ ] 已安装依赖：`pip install -r requirements.txt`
- [ ] 已启用至少一个监控平台（rolimons/tiktok_roblox/google_trends）
- [ ] 数据目录存在：`mkdir -p data logs`

## 🎯 测试运行

```bash
# 1. 测试导入
python3 -c "from src.roblox_monitor import RobloxGameMonitor; print('✓ 导入成功')"

# 2. 运行一次监控
./run_monitor.sh --once

# 3. 查看结果
cat data/roblox_games.json
```

## 📊 查看日志

```bash
# 查看最新日志
tail -f logs/roblox_monitor.log
```





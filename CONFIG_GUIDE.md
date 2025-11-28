# 监控配置指南

## 🎯 为什么监控没有数据？

可能的原因：

1. **监控平台未启用**
   - 检查 `config.yaml` 中 `rolimons`、`tiktok_roblox`、`google_trends` 的 `enabled` 是否为 `true`

2. **监控条件太严格**
   - 默认的 `min_growth_rate: 5.0`（500%增长率）可能太高
   - 默认的 `min_players: 100` 可能过滤掉了一些新游戏

3. **关键词不匹配**
   - 游戏名称不包含配置的关键词
   - 建议添加更多关键词或降低匹配要求

4. **数据源问题**
   - Rolimons 页面结构可能变化
   - TikTok 反爬虫机制
   - Google Trends API 限制

## 🔧 解决方案

### 方案1：使用 Web 配置界面（推荐）

1. 启动 Web 界面
   ```bash
   cd web
   npm run dev
   ```

2. 访问配置页面
   ```
   http://localhost:3000/settings
   ```

3. 配置监控条件：
   - **启用平台**：至少启用一个监控平台
   - **降低阈值**：
     - 最小增长率：从 5.0 降到 2.0（200%）
     - 最小在线人数：从 100 降到 50
   - **添加关键词**：添加更多游戏类型关键词

4. 保存配置并运行监控

### 方案2：手动编辑配置文件

编辑 `config.yaml`：

```yaml
platforms:
  rolimons:
    enabled: true  # 启用
    keywords:
      - brainrot
      - rng
      - tycoon
      - find the
      - obtain
      - simulator
    min_growth_rate: 2.0  # 降低到 200%
    min_players: 50  # 降低到 50 人

  tiktok_roblox:
    enabled: true  # 启用
    search_keywords:
      - roblox codes
      - roblox new game
    game_keywords:
      - brainrot
      - rng
      - tycoon

  google_trends:
    enabled: true  # 启用
    base_keywords:
      - roblox codes
      - roblox new game
```

## 📊 推荐的监控条件

### 新手配置（更容易匹配）

```yaml
rolimons:
  enabled: true
  keywords: []  # 空数组 = 匹配所有游戏
  min_growth_rate: 1.5  # 150% 增长率
  min_players: 20  # 20 人在线
```

### 进阶配置（更精准）

```yaml
rolimons:
  enabled: true
  keywords:
    - brainrot
    - rng
    - tycoon
  min_growth_rate: 3.0  # 300% 增长率
  min_players: 100  # 100 人在线
```

### 专业配置（最严格）

```yaml
rolimons:
  enabled: true
  keywords:
    - brainrot
    - find the
  min_growth_rate: 5.0  # 500% 增长率
  min_players: 500  # 500 人在线
```

## 🧪 测试配置

1. **保存配置后运行监控**
   ```bash
   ./run_monitor.sh --once
   ```

2. **查看日志**
   ```bash
   tail -f logs/roblox_monitor.log
   ```

3. **检查数据**
   ```bash
   cat data/roblox_games.json
   ```

## 💡 调试技巧

### 1. 查看详细日志

编辑 `config.yaml`：
```yaml
logging:
  level: "DEBUG"  # 改为 DEBUG 查看详细信息
```

### 2. 测试单个平台

临时禁用其他平台，只测试一个：
```yaml
platforms:
  rolimons:
    enabled: true
  tiktok_roblox:
    enabled: false  # 临时禁用
  google_trends:
    enabled: false  # 临时禁用
```

### 3. 降低所有阈值

如果还是没有数据，尝试：
- `min_growth_rate: 1.0`（100%，任何增长都匹配）
- `min_players: 1`（只要有在线人数就匹配）
- `keywords: []`（匹配所有游戏）

## 📝 常见问题

### Q: 为什么启用后还是没有数据？

A: 可能原因：
1. 当前确实没有符合条件的游戏
2. 数据源暂时不可用
3. 网络问题

**解决方案**：降低阈值，或检查日志文件

### Q: 如何知道监控是否在工作？

A: 查看日志文件：
```bash
tail -f logs/roblox_monitor.log
```

应该看到类似：
```
正在监控 rolimons...
从 Rolimons 获取了 X 个趋势游戏
```

### Q: 配置保存后需要重启吗？

A: 不需要。每次运行监控脚本时会读取最新配置。

## 🚀 快速开始

1. **访问配置页面**
   ```
   http://localhost:3000/settings
   ```

2. **启用至少一个平台**

3. **降低阈值**（更容易匹配）

4. **保存配置**

5. **运行监控**
   ```bash
   ./run_monitor.sh --once
   ```

6. **查看结果**
   ```
   http://localhost:3000
   ```





# 飞书多维表格配置指南

## 📋 步骤1：创建多维表格

1. 登录飞书，点击"多维表格"
2. 创建新的多维表格，命名为"选品机器人"

## 📊 步骤2：创建表结构

### 表1：词根配置表 (Config)

创建表，添加以下字段：

| 字段名 | 字段类型 | 说明 |
|--------|----------|------|
| 词根 | 文本 | 例如: AI Generator |
| 启用状态 | 单选 | 选项: 启用 / 停用 |

**操作步骤：**
1. 创建新表，命名为"词根配置"
2. 添加字段"词根"（文本类型）
3. 添加字段"启用状态"（单选类型）
   - 选项1: 启用
   - 选项2: 停用
4. 添加一些示例词根：
   - AI Generator
   - Image Converter
   - Text Formatter
   - Calculator
   - Code Generator

### 表2：选品机会表 (Opportunities)

创建表，添加以下字段：

| 字段名 | 字段类型 | 说明 | 示例 |
|--------|----------|------|------|
| 关键词 | 文本 | 抓取到的关键词 | Barbie selfie generator |
| 来源词根 | 文本 | 哪个词根搜出来的 | Generator |
| 飙升幅度 | 数字 | Google Trends 增长率 | 5000 |
| 工具属性 | 单选 | AI 判断的工具属性 | ⭐⭐⭐ (中等) |
| 用户意图 | 多行文本 | AI 分析的用户意图 | 用户想要上传照片自动生成... |
| MVP建议 | 多行文本 | AI 给出的 MVP 建议 | 一个简单的图片上传页... |
| 发现日期 | 日期 | 脚本运行日期 | 2025-11-23 |
| 状态 | 单选 | 人工后续标记 | 🆕 待看 |

**操作步骤：**
1. 创建新表，命名为"选品机会"
2. 依次添加上述字段
3. 对于"工具属性"字段，添加选项：
   - ⭐⭐⭐⭐⭐ (强)
   - ⭐⭐⭐⭐ (较强)
   - ⭐⭐⭐ (中等)
   - ⭐⭐ (较弱)
   - ⭐ (弱)
4. 对于"状态"字段，添加选项：
   - 🆕 待看
   - 🚀 待开发
   - 🗑️ 废弃

## 🔑 步骤3：创建飞书自建应用

1. 访问 [飞书开放平台](https://open.feishu.cn/)
2. 登录后，点击"创建企业自建应用"
3. 填写应用信息：
   - 应用名称：选品机器人
   - 应用描述：Google Trends 选品自动化工具
4. 获取 **App ID** 和 **App Secret**
   - 在"凭证与基础信息"页面可以找到

## 🔐 步骤4：配置应用权限

1. 在应用管理页面，点击"权限管理"
2. 添加以下权限：
   - `bitable:app:read` - 读取多维表格
   - `bitable:app:edit` - 编辑多维表格
3. 点击"申请权限"（如果是企业应用，可能需要管理员审批）

## 📝 步骤5：获取 Base Token 和 Table ID

### 获取 Base Token

1. 打开你创建的多维表格
2. 查看浏览器地址栏，URL 格式如下：
   ```
   https://example.feishu.cn/base/bascnXXXXXXXXXX
   ```
3. `bascnXXXXXXXXXX` 就是 **Base Token**

### 获取 Table ID

1. 打开对应的表（词根配置表或选品机会表）
2. 查看浏览器地址栏，URL 格式如下：
   ```
   https://example.feishu.cn/base/bascnXXXXXXXXXX/table/tblXXXXXXXXXX
   ```
3. `tblXXXXXXXXXX` 就是 **Table ID**

## ⚙️ 步骤6：配置系统

编辑 `config.yaml`：

```yaml
niche_hunter:
  enabled: true
  
  # 飞书多维表格配置
  feishu:
    app_id: "cli_xxxxxxxxxx"  # 从飞书开放平台获取
    app_secret: "xxxxxxxxxx"  # 从飞书开放平台获取
    base_token: "bascnxxxxxxxxxx"  # 从多维表格 URL 获取
    config_table_id: "tblxxxxxxxxxx"  # 词根配置表的 Table ID
    opportunities_table_id: "tblxxxxxxxxxx"  # 选品机会表的 Table ID

# 飞书通知配置（可选）
notifications:
  feishu:
    enabled: true
    webhook_url: "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxxxx"
```

### 获取 Webhook URL（可选）

1. 在飞书群聊中，点击"群设置" → "群机器人"
2. 添加"自定义机器人"
3. 复制 Webhook URL

## ✅ 步骤7：测试配置

```bash
# 测试运行
python3 niche_hunter_cli.py --once
```

如果配置正确，应该能够：
- 从飞书读取词根
- 抓取 Google Trends 数据
- 写入选品机会到飞书表格
- 发送通知（如果配置了）

## 🔍 字段名映射

如果飞书表格中的字段名与代码中的不一致，需要修改 `src/feishu_base.py` 中的字段映射：

```python
fields = {
    "关键词": opportunity.get('keyword', ''),  # 修改为你的字段名
    "来源词根": opportunity.get('seed_word', ''),  # 修改为你的字段名
    # ...
}
```

## 📝 注意事项

1. **权限审批**：企业应用可能需要管理员审批权限
2. **字段名**：确保字段名与代码中的一致（或修改代码）
3. **Base Token**：确保有访问权限
4. **API 限制**：注意飞书 API 的调用频率限制

## 🆘 常见问题

### Q: 提示"权限不足"

A: 检查是否已申请并审批了 `bitable:app:read` 和 `bitable:app:edit` 权限

### Q: 提示"Base Token 无效"

A: 检查 Base Token 是否正确，确保应用有访问该多维表格的权限

### Q: 字段写入失败

A: 检查字段名是否与代码中的一致，字段类型是否匹配

---

配置完成后，就可以使用选品机器人了！🚀



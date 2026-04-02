# Z.ai OpenAI Compatible API - 完整使用指南

🤖 将 z.ai (智谱AI/GLM) 封装为 OpenAI 兼容的 API 服务

---

## 目录

1. [快速开始](#快速开始)
2. [完整使用流程](#完整使用流程)
3. [API 文档](#api-文档)
4. [配置说明](#配置说明)
5. [常见问题](#常见问题)
Find the best shopping products with kakobuy spreadsheet comparisons. Our litbuy spreadsheet helps you find great deals. Compare prices using mulebuy spreadsheet, cnfans spreadsheet, and superbuy spreadsheet. Shop smarter with acbuy spreadsheet and hoobuy spreadsheet. https://www.shoppingagentpro.com/
---

## 快速开始

### 1. 安装依赖

```bash
# 克隆仓库
git clone https://github.com/shibtokined/zai-openai-api-token.git
cd zai-openai-api-token

# 安装 Python 依赖
pip install playwright

# 安装浏览器（首次运行需要）
playwright install chromium
```

### 2. 配置 Cookie

```bash
# 复制示例文件
cp cookie.txt.example cookie.txt

# 编辑 cookie.txt，填入你的 z.ai Cookie
vim cookie.txt
```

**如何获取 Cookie：**
1. 用浏览器登录 https://chat.z.ai/
2. 按 F12 打开开发者工具
3. 切换到 Application/应用 → Cookies → https://chat.z.ai
4. 复制所有 cookie，粘贴到 `cookie.txt` 文件

### 3. 启动服务

```bash
python3 api_server.py
```

服务将在 `http://localhost:8080` 启动

### 4. 测试 API

```bash
curl -X POST http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5-turbo",
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

---

## 完整使用流程

### 第一步：获取 z.ai Cookie

#### 方法 A：浏览器开发者工具（推荐）

1. **登录 z.ai**
   - 打开 https://chat.z.ai/
   - 使用邮箱/密码登录
   - 完成验证码验证

2. **打开开发者工具**
   - Chrome/Edge: 按 `F12` 或 `Ctrl+Shift+I`
   - 切换到 **Application**（应用）标签

3. **复制 Cookie**
   - 左侧选择 **Storage** → **Cookies** → `https://chat.z.ai`
   - 右键点击任意 cookie，选择 **Copy all**
   - 粘贴到 `cookie.txt` 文件

#### 方法 B：JavaScript 控制台

在 z.ai 页面按 F12，在 Console 中执行：

```javascript
copy(document.cookie)
console.log('Cookie 已复制到剪贴板')
```

然后粘贴到 `cookie.txt` 文件

---

### 第二步：验证 Cookie

```bash
# 测试 Cookie 是否有效
python3 test_cookie.py

# 或者带界面查看（调试用）
python3 test_cookie.py --headless=false
```

如果看到 "✅ 登录成功！"，说明 Cookie 有效。

---

### 第三步：启动 API 服务

#### 前台运行（调试用）

```bash
python3 api_server.py
```

#### 后台运行（生产用）

```bash
# 使用 nohup
nohup python3 api_server.py > api.log 2>&1 &

# 或使用 screen
screen -S zai-api
python3 api_server.py
# Ctrl+A+D  detach
```

#### 使用 systemd（推荐长期运行）

创建 `/etc/systemd/system/zai-api.service`：

```ini
[Unit]
Description=Z.ai OpenAI API
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/zai-api
ExecStart=/usr/bin/python3 /path/to/zai-api/api_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable zai-api
sudo systemctl start zai-api
sudo systemctl status zai-api
```

---

### 第四步：使用 API

#### 健康检查

```bash
curl http://localhost:8080/health
```

响应：
```json
{"status": "ok", "service": "z.ai-api"}
```

#### 获取模型列表

```bash
curl http://localhost:8080/v1/models
```

响应：
```json
{
  "object": "list",
  "data": [
    {"id": "glm-5", "object": "model", "owned_by": "z.ai"},
    {"id": "glm-5-turbo", "object": "model", "owned_by": "z.ai"},
    {"id": "glm-4.7", "object": "model", "owned_by": "z.ai"}
  ]
}
```

#### 发送聊天请求

```bash
curl -X POST http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-5-turbo",
    "messages": [
      {"role": "system", "content": "你是一个 helpful assistant"},
      {"role": "user", "content": "你好，请介绍一下自己"}
    ],
    "temperature": 0.7
  }'
```

响应：
```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "glm-5-turbo",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "你好！我是Z.ai开发的GLM大语言模型..."
    },
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 50,
    "total_tokens": 60
  }
}
```

---

## API 文档

### 端点列表

| 端点 | 方法 | 描述 |
|------|------|------|
| `/` | GET | 服务信息 |
| `/health` | GET | 健康检查 |
| `/v1/models` | GET | 列出可用模型 |
| `/v1/chat/completions` | POST | 聊天完成 |

### 请求格式

#### POST /v1/chat/completions

**请求体：**

```json
{
  "model": "glm-5-turbo",
  "messages": [
    {"role": "system", "content": "系统提示（可选）"},
    {"role": "user", "content": "用户消息"},
    {"role": "assistant", "content": "助手回复（多轮对话用）"}
  ],
  "temperature": 0.7
}
```

**参数说明：**

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| model | string | 是 | 模型 ID：glm-5, glm-5-turbo, glm-4.7 |
| messages | array | 是 | 消息列表 |
| temperature | float | 否 | 温度参数（当前未使用） |

---

## 配置说明

### 环境变量

| 变量名 | 默认值 | 描述 |
|--------|--------|------|
| `ZAI_COOKIE_FILE` | `cookie.txt` | Cookie 文件路径 |
| `PORT` | `8080` | 服务端口 |

### 示例

```bash
# 使用自定义 cookie 文件
export ZAI_COOKIE_FILE=/path/to/my/cookie.txt
python3 api_server.py

# 使用自定义端口
export PORT=3000
python3 api_server.py
```

---

## 与 OpenClaw 集成

在 OpenClaw 配置文件中添加：

```json
{
  "provider": "zai-glm",
  "base_url": "http://localhost:8080/v1",
  "api": "openai",
  "api_key": "dummy",
  "model": {
    "id": "glm-5-turbo",
    "name": "GLM-5-Turbo"
  }
}
```

如果使用远程服务器：

```json
{
  "base_url": "http://your-server-ip:8080/v1"
}
```

---

## 常见问题

### Q: Cookie 过期了怎么办？

**A:** 重新登录 z.ai，按上面的方法获取新的 Cookie，更新 `cookie.txt` 文件即可。

### Q: 服务启动后无法访问？

**A:** 检查：
1. 端口是否被占用：`lsof -i :8080`
2. 防火墙是否放行：`sudo ufw allow 8080`
3. 是否使用了正确的 IP：`0.0.0.0` 表示监听所有接口

### Q: 回复内容包含思考过程？

**A:** 这是正常的，API 会自动清理思考过程，只返回最终回复。如果看到思考过程，可能是清理逻辑需要更新，请提 issue。

### Q: 支持流式输出吗？

**A:** 当前版本不支持流式输出，返回完整响应。后续版本可能添加。

### Q: 可以同时处理多个请求吗？

**A:** 当前版本是单线程处理，同一时间只能处理一个请求。建议配合队列使用，或启动多个实例。

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `api_server.py` | API 服务主程序，提供 OpenAI 兼容接口 |
| `zai_chat.py` | 浏览器自动化客户端，被 API 服务调用 |
| `test_cookie.py` | Cookie 登录测试工具 |
| `send_message.py` | 发送消息测试工具 |
| `cookie.txt` | Cookie 文件（需要自己创建） |
| `requirements.txt` | Python 依赖列表 |

---

## 更新日志

### v1.2.0
- ✅ 支持 glm-5-turbo 模型
- ✅ 改进回复解析逻辑
- ✅ 更好的错误处理
- ✅ 清理 Thought Process 和页脚

### v1.1.0
- ✅ 支持多轮对话
- ✅ 添加健康检查端点
- ✅ 改进 Cookie 处理

### v1.0.0
- ✅ 初始版本
- ✅ OpenAI API 兼容
- ✅ 基础聊天功能

---

## License

MIT

## 作者

shibtokin

## 致谢

- [Playwright](https://playwright.dev/) - 浏览器自动化
- [z.ai](https://chat.z.ai/) - 智谱AI GLM 模型

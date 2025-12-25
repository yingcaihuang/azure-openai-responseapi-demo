# OpenAI Responses API 快速参考指南

## 📊 核心规范速查表

### 支持的模型对比

```
模型名称    发布时间   推理能力  视觉   音频   最大输入  最大输出   MCP支持
─────────────────────────────────────────────────────────────────────
gpt-5.2    2025-04   高级    ✓     ✓     128K     16K      ✓
gpt-5      2025-01   高级    ✓     ✓     128K     16K      ✓
gpt-4o     2024-05   基础    ✓     ✓     128K      4K      ✓
gpt-4o-mi  2024-07   基础    ✓     ✓     128K      4K      ✓
o3         2025-01   最强    ✗     ✗     128K     100K     ✗
o3-mini    2025-01   强      ✗     ✗     128K     100K     ✗
```

### API 调用基本模板

```python
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

# 基础调用
response = client.responses.create(
    model="gpt-5.2",
    input="您的问题"
)

# 流式调用
for event in client.responses.create(
    model="gpt-5.2",
    input="您的问题",
    stream=True
):
    if hasattr(event, 'delta'):
        print(event.delta, end="", flush=True)
```

---

## 📝 常见参数速查

| 参数 | 类型 | 范围/选项 | 默认值 | 说明 |
|------|------|---------|--------|------|
| `model` | str | gpt-5.2, o3 等 | 必需 | 模型名称 |
| `input` | str/list | 任意 | 必需 | 输入内容 |
| `stream` | bool | True/False | False | 是否流式 |
| `temperature` | float | 0.0-2.0 | 1.0 | 创意度 |
| `top_p` | float | 0.0-1.0 | 1.0 | 核心采样 |
| `max_completion_tokens` | int | 1-max | 无限 | 最大输出 |
| `reasoning.type` | str | extended/standard/basic | None | 推理类型 |
| `reasoning.budget_tokens` | int | 1K-100K | None | 推理预算 |

---

## 🔄 流式事件类型

| 事件类型 | 说明 | 获取内容方式 |
|---------|------|-----------|
| `response.created` | 响应创建 | 获取 response ID |
| `response.text.delta` | 文本片段 | `event.delta` |
| `response.text.done` | 文本完成 | `event.content` |
| `response.reasoning.text.delta` | 推理文本 | `event.delta` |
| `response.tool_call.*` | 工具调用 | 查看工具结果 |
| `response.mcp_call.*` | MCP 调用 | 查看 MCP 结果 |
| `response.completed` | 全部完成 | `event.status` |
| `response.failed` | 执行失败 | `event.error` |

---

## ⚠️ 错误处理速查

| 错误代码 | HTTP | 处理方式 |
|---------|------|--------|
| `AuthenticationError` | 401 | 检查 API 密钥 |
| `RateLimitError` | 429 | 指数退避重试 |
| `InternalServerError` | 500+ | 重试或等待 |
| `BadRequestError` | 400 | 检查参数 |
| `PermissionDeniedError` | 403 | 检查权限 |

```python
# 错误处理模板
try:
    response = client.responses.create(...)
except openai.RateLimitError:
    # 速率限制：等待后重试
    time.sleep(2 ** retry_count)
except openai.APIConnectionError:
    # 连接错误：重试
    pass
except openai.AuthenticationError:
    # 认证错误：检查密钥
    pass
```

---

## 🛠️ 工具配置速查

### Function 工具
```python
{
    "type": "function",
    "name": "my_function",
    "description": "描述...",
    "parameters": {
        "type": "object",
        "properties": {
            "param": {"type": "string"}
        },
        "required": ["param"]
    }
}
```

### MCP 工具
```python
{
    "type": "mcp",
    "name": "tool_name",
    "server": {
        "command": "python",
        "args": ["server.py"]
    }
}
```

---

## 💰 成本估算参考

### gpt-5.2 定价
```
输入:  $0.001 / 1K tokens
输出:  $0.004 / 1K tokens
推理:  基于预算 tokens 额外计费
```

### 成本计算示例
```python
input_tokens = 1000
output_tokens = 500

cost = (input_tokens * 0.001 + output_tokens * 0.004) / 1000
# cost = (1.0 + 2.0) / 1000 = $0.003
```

---

## ✅ 推理配置指南

### 快速选择
```
难度 | 推荐模型 | 预算 | 成本倍数
─────────────────────────────
简单 | gpt-4o | 1K | 1x
中等 | gpt-5.2 | 5K | 2x
困难 | o3-mini | 20K | 8x
非常困难 | o3 | 50K | 40x
```

### 推理输出处理
```python
# 获取推理文本
reasoning = [item.content for item in response.output 
             if item.type == 'reasoning']

# 获取最终输出
output = [item.content for item in response.output 
          if item.type == 'output_text']
```

---

## 🔒 安全最佳实践

```python
# ✓ 推荐做法
import os
api_key = os.getenv("AZURE_OPENAI_API_KEY")
endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

# 配置超时和重试
client = AzureOpenAI(
    api_key=api_key,
    api_version="2025-04-01-preview",
    azure_endpoint=endpoint,
    timeout=30.0,
    max_retries=3
)

# ✗ 避免做法
# api_key = "sk-xxxx"  # 不要硬编码！
```

---

## 🎯 完整快速示例

```python
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

# 1. 简单调用
response = client.responses.create(
    model="gpt-5.2",
    input="1+1=?"
)
print(response.output[0].content)

# 2. 流式调用
for event in client.responses.create(
    model="gpt-5.2",
    input="计数到 5",
    stream=True
):
    if event.type == "response.text.delta":
        print(event.delta, end="", flush=True)

# 3. 带推理
response = client.responses.create(
    model="o3",
    input="证明 2+2=4",
    reasoning={"type": "extended", "budget_tokens": 10000}
)
for item in response.output:
    print(f"{item.type}: {item.content}")

# 4. 错误处理
try:
    response = client.responses.create(...)
except Exception as e:
    print(f"错误: {e}")
```

---

## 📚 参考资源

| 资源 | 链接 |
|-----|------|
| 官方文档 | https://platform.openai.com/docs/api-reference/responses |
| Python SDK | https://github.com/openai/openai-python |
| 问题报告 | https://help.openai.com |

---

**最后更新**: 2025-12-25

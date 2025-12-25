# OpenAI Responses API 完整规范指南

## 📋 目录

1. [API 基础信息](#api-基础信息)
2. [请求规范](#请求规范)
3. [响应规范](#响应规范)
4. [流式处理规范](#流式处理规范)
5. [推理能力](#推理能力)
6. [工具使用 (MCP)](#工具使用-mcp)
7. [错误处理](#错误处理)
8. [最佳实践](#最佳实践)

---

## API 基础信息

### 端点

```
POST https://{resource-name}.openai.azure.com/openai/responses?api-version=2025-04-01-preview
```

### 支持的模型

| 模型 | 推理 | 视觉 | 音频 | MCP | 最大输出 |
|------|------|------|------|-----|---------|
| o3 | ✅ extended/standard/basic | ✅ | ❌ | ✅ | 100K token |
| gpt-5.2 | ✅ standard/basic | ✅ | ❌ | ✅ | 80K token |
| gpt-4o | ✅ basic | ✅ | ✅ | ✅ | 50K token |
| gpt-4o mini | ❌ | ✅ | ✅ | ✅ | 16K token |

### API 版本要求

- **最低版本**：`2025-03-01-preview`
- **推荐版本**：`2025-04-01-preview` (最新)

---

## 请求规范

### 基础请求结构

```json
{
  "model": "gpt-5.2",
  "input": "用户输入文本",
  "stream": false
}
```

### 必需参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `model` | string | 模型名称（o3, gpt-5.2, gpt-4o 等） |
| `input` 或 `previous_response_id` | string | 用户输入或前一个响应 ID (二选一必需) |

### 可选参数

#### 1. 流式控制

```json
{
  "stream": true  // 默认 false
}
```

- `true`：返回 Server-Sent Events 流
- `false`：等待完整响应

#### 2. 文本输出配置

```json
{
  "text": {
    "verbosity": "medium",
    "format": {
      "type": "text"
    }
  }
}
```

**verbosity 选项**：
- `short`：简洁回答
- `medium`：标准回答（默认）
- `high`：详细回答

#### 3. 推理能力配置

```json
{
  "reasoning": {
    "effort": "medium",
    "generate_summary": false
  }
}
```

**effort 选项**（按模型支持）：
- `low` / `basic`：快速推理
- `medium` / `standard`：均衡推理
- `high` / `extended`：深度推理（仅 o3）

#### 4. 工具使用 (MCP)

```json
{
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "get_weather",
        "description": "获取天气信息",
        "parameters": {
          "type": "object",
          "properties": {
            "city": {
              "type": "string",
              "description": "城市名称"
            }
          },
          "required": ["city"]
        }
      }
    }
  ],
  "tool_choice": "auto"
}
```

**tool_choice 选项**：
- `"auto"`：模型可选择使用工具
- `"required"`：必须使用工具
- 指定工具名：`{"type": "function", "function": {"name": "tool_name"}}`

#### 5. 元数据

```json
{
  "metadata": {
    "session_id": "abc123",
    "user_type": "premium"
  },
  "user_id": "user_001"
}
```

#### 6. 完整示例

```python
response = client.responses.create(
    model="gpt-5.2",
    input="证明 2+2=5 哪里错了？",
    stream=False,
    text={
        "verbosity": "medium",
        "format": {"type": "text"}
    },
    reasoning={
        "effort": "medium"
    },
    metadata={
        "session_id": "test_001"
    },
    user_id="user_123"
)
```

---

## 响应规范

### 响应结构

```json
{
  "id": "resp_xxx",
  "object": "response",
  "created_at": 1704067200,
  "model": "gpt-5.2",
  "status": "completed",
  "output": [
    {
      "id": "msg_xxx",
      "type": "message",
      "role": "assistant",
      "content": [
        {
          "type": "text",
          "text": "回答内容..."
        }
      ]
    }
  ],
  "usage": {
    "input_tokens": 100,
    "output_tokens": 150
  }
}
```

### 响应字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 响应唯一标识符 |
| `object` | string | 固定为 "response" |
| `created_at` | number | Unix 时间戳 |
| `model` | string | 使用的模型 |
| `status` | string | 完成状态（completed, failed, expired） |
| `output` | array | 输出项数组 |
| `usage` | object | Token 使用统计 |

### 输出项类型

| 类型 | 说明 |
|------|------|
| `message` | 文本消息 |
| `reasoning` | 推理过程 |
| `tool_use` | 工具调用 |
| `tool_result` | 工具执行结果 |

---

## 流式处理规范

### Server-Sent Events (SSE) 格式

```
event: response.created
data: {"response": {...}}

event: response.in_progress
data: {"response": {...}}

event: response.output_text.delta
data: {"delta": "文本片段", ...}

event: response.done
data: [DONE]
```

### 流式事件类型

| 事件 | 说明 |
|------|------|
| `response.created` | 响应创建 |
| `response.in_progress` | 处理中 |
| `response.output_item.added` | 输出项新增 |
| `response.output_item.done` | 输出项完成 |
| `response.content_part.added` | 内容部分新增 |
| `response.content_part.done` | 内容部分完成 |
| `response.output_text.delta` | 文本增量 (重要) |
| `response.output_text.done` | 文本完成 |
| `response.done` | 完全完成 |

### 流式处理示例

```python
response = client.responses.create(
    model="gpt-5.2",
    input="你的问题",
    stream=True
)

for event in response:
    if hasattr(event, 'delta') and event.delta:
        print(event.delta, end="", flush=True)
```

---

## 推理能力

### 推理配置

```python
response = client.responses.create(
    model="gpt-5.2",
    input="复杂问题",
    reasoning={
        "effort": "medium",
        "generate_summary": True
    }
)
```

### 推理输出结构

```python
# 遍历输出
for item in response.output:
    if hasattr(item, 'type'):
        if item.type == 'reasoning':
            # 处理推理过程
            print("推理过程:", item.content)
        elif item.type == 'message':
            # 处理最终答案
            print("答案:", item.content)
```

### 推理成本倍数

| 模型 | Basic | Standard | Extended |
|------|-------|----------|----------|
| o3 | 1x | 2x | 10x |
| gpt-5.2 | - | 2x | - |
| gpt-4o | - | 1.5x | - |

---

## 工具使用 (MCP)

### MCP 工具定义规范

遵循 OpenAI Function Calling 标准：

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "tool_name",  # 必需：工具名称
            "description": "工具描述",  # 必需：简要描述
            "parameters": {
                "type": "object",
                "properties": {
                    "param1": {
                        "type": "string",
                        "description": "参数描述"
                    }
                },
                "required": ["param1"]  # 必需参数列表
            }
        }
    }
]
```

### 工具调用流程

```python
# 1. 定义工具
tools = [...]

# 2. 发送请求
response = client.responses.create(
    model="gpt-5.2",
    input="用户问题",
    tools=tools,
    tool_choice="auto"
)

# 3. 检查工具调用
for item in response.output:
    if hasattr(item, 'content'):
        for part in item.content:
            if hasattr(part, 'type') and part.type == 'tool_use':
                tool_name = part.name
                tool_args = part.input
                # 执行工具逻辑
```

### 模型工具支持情况

| 模型 | 工具支持 | 最多工具数 |
|------|--------|----------|
| o3 | ✅ | 128 |
| gpt-5.2 | ✅ | 128 |
| gpt-4o | ✅ | 128 |
| gpt-4o mini | ✅ | 128 |

---

## 错误处理

### HTTP 状态码

| 状态码 | 错误 | 说明 |
|--------|------|------|
| 400 | Bad Request | 参数错误 |
| 401 | Unauthorized | 认证失败 |
| 403 | Forbidden | 权限不足/配额超限 |
| 404 | Not Found | 资源不存在 |
| 429 | Too Many Requests | 限流 |
| 500 | Internal Server Error | 服务器错误 |
| 503 | Service Unavailable | 服务不可用 |

### 错误响应格式 (RFC 7807)

```json
{
  "error": {
    "message": "错误描述",
    "type": "invalid_request_error",
    "param": "参数名（如适用）",
    "code": "error_code"
  }
}
```

### 常见错误代码

| 错误代码 | 原因 | 解决方案 |
|---------|------|---------|
| `missing_required_parameter` | 缺少必需参数 | 检查 model/input 是否提供 |
| `invalid_request_error` | 请求格式错误 | 验证 JSON 格式 |
| `invalid_model` | 模型名称错误 | 使用支持的模型名 |
| `model_not_found` | 模型未部署 | 检查 Azure 部署 |
| `rate_limit_exceeded` | 超过限流 | 等待后重试 |
| `invalid_api_key` | API 密钥错误 | 检查认证信息 |

### 错误处理示例

```python
try:
    response = client.responses.create(...)
except Exception as e:
    if hasattr(e, 'status_code'):
        if e.status_code == 400:
            print("参数错误:", e)
        elif e.status_code == 429:
            print("限流，请稍后重试")
        elif e.status_code == 500:
            print("服务器错误")
```

---

## 最佳实践

### 1. 超时和重试

```python
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key=api_key,
    api_version="2025-04-01-preview",
    azure_endpoint=endpoint,
    timeout=60.0,  # 超时时间
    max_retries=3  # 重试次数
)
```

### 2. 流式处理最佳实践

```python
# ✅ 好的做法
response = client.responses.create(
    model="gpt-5.2",
    input="问题",
    stream=True
)

for event in response:
    if hasattr(event, 'delta') and event.delta:
        print(event.delta, end="", flush=True)

# ❌ 避免的做法
# 不要试图修改事件对象或保存所有事件
```

### 3. 推理使用建议

```python
# 对于需要深度思考的问题
response = client.responses.create(
    model="gpt-5.2",
    input="复杂的逻辑问题",
    reasoning={
        "effort": "medium"  # 或 "high" 如果预算允许
    }
)
```

### 4. 工具使用建议

```python
# ✅ 明确的工具定义
tools = [
    {
        "type": "function",
        "function": {
            "name": "specific_tool_name",
            "description": "明确的功能描述",
            "parameters": {...}
        }
    }
]

# ❌ 避免过多工具
# 保持工具数量 < 20，工具定义清晰
```

### 5. 成本优化

```python
# 按需选择
# - 简单问题：使用 gpt-4o mini
# - 中等复杂：使用 gpt-5.2 + 基础推理
# - 复杂问题：使用 gpt-5.2 + 标准推理
# - 最困难问题：使用 o3 + extended 推理

response = client.responses.create(
    model="gpt-5.2",  # 根据复杂度选择
    input="问题",
    reasoning={"effort": "medium"}  # 根据需要启用推理
)
```

### 6. 元数据和追踪

```python
# 添加元数据便于追踪和分析
response = client.responses.create(
    model="gpt-5.2",
    input="问题",
    metadata={
        "session_id": session_id,
        "feature": "feature_name",
        "version": "1.0"
    },
    user_id=user_id
)
```

---

## 检查清单

在部署到生产前检查：

- [ ] 正确的 API 版本（≥ 2025-03-01-preview）
- [ ] 正确的模型名称
- [ ] 错误处理完善
- [ ] 超时和重试配置
- [ ] 流式处理正确（如使用）
- [ ] 推理参数适当（成本考虑）
- [ ] 工具定义规范
- [ ] 元数据记录完整
- [ ] 限流处理
- [ ] 日志和监控

---

## 相关资源

- [OpenAI API 文档](https://platform.openai.com/docs/api-reference)
- [Azure OpenAI 文档](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [RFC 7807 - Problem Details](https://tools.ietf.org/html/rfc7807)

---

**最后更新**: 2025-12-25  
**API 版本**: 2025-04-01-preview

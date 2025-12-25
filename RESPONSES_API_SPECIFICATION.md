# OpenAI Responses API 官方规范与标准

**更新日期**: 2025年12月25日  
**API 版本**: 2025-04-01-preview（最新版本）  
**Python 库版本**: openai>=2.14.0

---

## 📋 目录

1. [完整的 API 参数规范](#1-完整的-api-参数规范)
2. [支持的模型列表](#2-支持的模型列表)
3. [请求和响应格式](#3-请求和响应格式)
4. [流式处理标准](#4-流式处理标准)
5. [错误处理规范](#5-错误处理规范)
6. [Model Context Protocol 支持](#6-model-context-protocol-mcp-支持)
7. [推理能力配置](#7-推理reasoning能力配置)
8. [安全和合规要求](#8-安全和合规要求)

---

## 1. 完整的 API 参数规范

### 1.1 create() 方法的完整参数列表

```python
client.responses.create(
    # ============ 必需参数 ============
    model: str,              # 模型名称（见支持的模型列表）
    
    # ============ 输入参数 ============
    input: str | list,       # 输入文本或消息列表
    
    # ============ 可选流式处理 ============
    stream: bool = False,    # 是否启用流式处理（默认：False）
    
    # ============ 指令和配置 ============
    instructions: str = None,        # 系统指令/角色描述
    
    # ============ 文本格式配置 ============
    text: dict = None,       # 文本输出配置
    # 示例:
    # text={
    #     "verbosity": "medium",       # 输出详细度：short/medium/high
    #     "format": {
    #         "type": "text"           # 文本格式
    #     }
    # }
    
    # ============ 工具配置 ============
    tools: list = None,      # 可用的工具列表
    tool_choice: str = "auto",  # 工具选择策略：auto/none/required/tool_name
    
    # ============ 推理配置 ============
    reasoning: dict = None,  # 推理能力配置（见第7部分详细说明）
    # 示例:
    # reasoning={
    #     "type": "extended",          # 推理类型
    #     "budget_tokens": 10000       # 预算 token 数
    # }
    
    # ============ 响应格式 ============
    response_format: dict = None,  # 响应格式定义
    # 支持的格式：
    # {"type": "text"}
    # {"type": "json_object"}
    # {"type": "json_schema", "json_schema": {...}}
    
    # ============ 模型参数 ============
    temperature: float = 1.0,       # 创意度 (0.0-2.0)
    top_p: float = 1.0,            # 核心采样 (0.0-1.0)
    max_completion_tokens: int = None,  # 最大输出 token 数
    
    # ============ Azure 特定参数 ============
    api_version: str = "2025-04-01-preview",
    
    # ============ 高级参数 ============
    metadata: dict = None,   # 自定义元数据
    modalities: list = None, # 支持的模式（如 "text", "audio"）
    include: list = None,    # 要包含的额外信息
    
    # ============ 上下文管理 ============
    request_timeout: float = None,  # 请求超时时间
)
```

### 1.2 参数详细说明

#### input 参数
支持两种格式：

**格式1：简单字符串**
```python
input="什么是云计算？"
```

**格式2：消息列表**
```python
input=[
    {
        "role": "user",
        "content": [
            {"type": "input_text", "text": "分析这个数据..."},
            {"type": "input_image", "image_url": "https://..."},
            {"type": "input_file", "file_id": "file-xxx"}
        ]
    }
]
```

#### tools 参数
支持的工具类型：

| 工具类型 | 描述 | 使用场景 |
|---------|------|--------|
| `function` | 函数调用工具 | 执行自定义业务逻辑 |
| `code_interpreter` | 代码解释器 | 执行 Python 代码 |
| `file_search` | 文件搜索 | 在上传的文件中搜索信息 |
| `web_search` | 网页搜索 | 搜索互联网信息 |
| `mcp` | MCP 工具 | 使用 Model Context Protocol（见第6部分） |
| `computer` | 计算机使用 | 通过截图和点击操作计算机 |
| `apply_patch` | 补丁应用 | 应用代码补丁 |
| `shell` | Shell 命令 | 执行系统命令 |

#### text 参数配置
```python
text={
    "verbosity": "medium",  # short | medium | high
    "format": {
        "type": "text"      # 输出为纯文本
    }
}
```

---

## 2. 支持的模型列表

### 2.1 当前可用模型（2025年12月）

| 模型名称 | 发布时间 | 推理能力 | 视觉能力 | 音频能力 | 最大 Context | 最大 Output |
|---------|---------|--------|--------|--------|-------------|-----------|
| `gpt-5.2` | 2025-04 | ✓ 高级 | ✓ | ✓ | 128K | 16K |
| `gpt-5` | 2025-01 | ✓ 高级 | ✓ | ✓ | 128K | 16K |
| `gpt-4o` | 2024-05 | ✓ 基础 | ✓ | ✓ | 128K | 4K |
| `gpt-4o-mini` | 2024-07 | ✓ 基础 | ✓ | ✓ | 128K | 4K |
| `o3` | 2025-01 | ✓ 最强 | ✗ | ✗ | 128K | 100K |
| `o3-mini` | 2025-01 | ✓ 强 | ✗ | ✗ | 128K | 100K |
| `o4-mini` | 2025-01 | ✓ 强 | ✗ | ✗ | 128K | 100K |

### 2.2 模型特性矩阵

```python
# Responses API 支持的模型
RESPONSES_API_MODELS = {
    "gpt-5.2": {
        "capabilities": ["text", "vision", "audio"],
        "reasoning": "extended",
        "max_input_tokens": 128000,
        "max_output_tokens": 16000,
        "supports_streaming": True,
        "supports_mcp": True,
    },
    "o3": {
        "capabilities": ["text", "reasoning"],
        "reasoning": "deep",
        "max_input_tokens": 128000,
        "max_output_tokens": 100000,
        "supports_streaming": True,
        "supports_mcp": False,
    },
}
```

---

## 3. 请求和响应格式

### 3.1 基本请求格式

```bash
POST https://<endpoint>/openai/deployments/<deployment-name>/responses?api-version=2025-04-01-preview
Content-Type: application/json
Authorization: Bearer <api-key>

{
  "model": "gpt-5.2",
  "input": "您的问题或指令",
  "stream": false
}
```

### 3.2 成功响应格式（非流式）

```json
{
  "id": "resp-12345abcde",
  "object": "response",
  "created": 1735123456,
  "model": "gpt-5.2",
  "status": "completed",
  "output": [
    {
      "type": "output_text",
      "content": "响应内容文本..."
    }
  ],
  "input": "您的问题或指令",
  "usage": {
    "input_tokens": 150,
    "output_tokens": 250,
    "total_tokens": 400,
    "input_token_details": {
      "cache_creation_input_tokens": 0,
      "cache_read_input_tokens": 0
    },
    "output_token_details": {
      "reasoning_tokens": 100
    }
  },
  "system_fingerprint": "fp_xxxxxxx",
  "metadata": {}
}
```

### 3.3 响应输出类型

| 输出类型 | 说明 | 示例 |
|---------|------|------|
| `output_text` | 文本输出 | `{"type": "output_text", "content": "..."}` |
| `output_audio` | 音频输出 | `{"type": "output_audio", "transcript": "...", "audio": "..."}` |
| `reasoning` | 推理过程 | `{"type": "reasoning", "content": "..."}` |
| `tool_use` | 工具调用结果 | `{"type": "tool_use", "tool_name": "...", "output": {...}}` |
| `refusal` | 拒绝响应 | `{"type": "refusal", "content": "不能执行此操作"}` |

### 3.4 错误响应格式

```json
{
  "error": {
    "message": "错误描述信息",
    "type": "invalid_request_error",
    "param": "parameter_name",
    "code": "invalid_value"
  }
}
```

---

## 4. 流式处理标准

### 4.1 流式响应事件类型

```python
# 启用流式处理
response = client.responses.create(
    model="gpt-5.2",
    input="您的问题",
    stream=True
)

for event in response:
    # 所有可能的事件类型：
    # 1. response.created
    # 2. response.content_part.added
    # 3. response.text.delta / response.text.done
    # 4. response.audio.delta / response.audio.done
    # 5. response.reasoning.text.delta / response.reasoning.text.done
    # 6. response.tool_call.*.delta / response.tool_call.*.done
    # 7. response.mcp_call.*.delta / response.mcp_call.*.done
    # 8. response.completed
    # 9. response.failed
    # 10. response.cancelled
    
    if hasattr(event, 'type'):
        print(f"Event type: {event.type}")
    
    if hasattr(event, 'delta'):
        print(f"Content: {event.delta}")
```

### 4.2 流式处理事件结构

```json
{
  "event": "response.text.delta",
  "data": {
    "id": "resp-12345",
    "type": "response.text.delta",
    "delta": "文本内容片段"
  }
}
```

### 4.3 Server-Sent Events (SSE) 格式

```
data: {"event":"response.created","data":{"id":"resp-xxx"}}

data: {"event":"response.content_part.added","data":{"type":"text"}}

data: {"event":"response.text.delta","data":{"delta":"您好"}}

data: {"event":"response.text.delta","data":{"delta":"，我是"}}

data: {"event":"response.text.done","data":{"content":"您好，我是 AI 助手"}}

data: {"event":"response.completed","data":{"status":"completed"}}
```

### 4.4 流式处理最佳实践

```python
import json
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

def process_streaming_response():
    response = client.responses.create(
        model="gpt-5.2",
        input="请详细解释量子计算",
        stream=True
    )
    
    reasoning_content = ""
    message_content = ""
    
    for event in response:
        event_type = event.type if hasattr(event, 'type') else type(event).__name__
        
        # 处理推理文本
        if event_type == "response.reasoning.text.delta":
            if hasattr(event, 'delta'):
                reasoning_content += event.delta
                print(f"[推理] {event.delta}", end="", flush=True)
        
        # 处理主要输出
        elif event_type == "response.text.delta":
            if hasattr(event, 'delta'):
                message_content += event.delta
                print(event.delta, end="", flush=True)
        
        # 处理完成事件
        elif event_type == "response.completed":
            print(f"\n✓ 响应完成")
        
        # 处理工具调用
        elif "tool_call" in event_type:
            print(f"\n[工具调用] {event_type}")
        
        # 处理错误
        elif event_type == "response.failed":
            print(f"\n✗ 响应失败: {event.error if hasattr(event, 'error') else 'Unknown error'}")
```

---

## 5. 错误处理规范

### 5.1 HTTP 状态码和错误映射

| HTTP 代码 | 错误类型 | 说明 | 推荐处理 |
|----------|---------|------|--------|
| 400 | `BadRequestError` | 请求参数无效 | 检查请求参数格式 |
| 401 | `AuthenticationError` | API 密钥无效/过期 | 验证 API 密钥 |
| 403 | `PermissionDeniedError` | 权限不足 | 检查访问权限 |
| 404 | `NotFoundError` | 资源不存在 | 检查模型名称、资源ID |
| 409 | `ConflictError` | 请求冲突 | 稍后重试 |
| 422 | `UnprocessableEntityError` | 无法处理的实体 | 验证输入数据类型 |
| 429 | `RateLimitError` | 超出速率限制 | 实现指数退避重试 |
| 500+ | `InternalServerError` | 服务器错误 | 实现重试逻辑 |

### 5.2 完整的错误处理示例

```python
import openai
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

def safe_response_create(input_text, max_retries=3):
    """
    安全的 Responses API 调用，包含完整的错误处理
    """
    for attempt in range(max_retries):
        try:
            response = client.responses.create(
                model="gpt-5.2",
                input=input_text,
                stream=False
            )
            return response
            
        except openai.RateLimitError as e:
            wait_time = 2 ** attempt  # 指数退避
            print(f"速率限制，{wait_time}秒后重试...")
            import time
            time.sleep(wait_time)
            
        except openai.APIConnectionError as e:
            print(f"连接错误: {e.__cause__}")
            if attempt < max_retries - 1:
                continue
            else:
                raise
                
        except openai.AuthenticationError as e:
            print(f"认证错误: API 密钥无效")
            raise
            
        except openai.APIStatusError as e:
            print(f"API 错误 ({e.status_code}): {e.message}")
            if e.status_code >= 500:
                # 服务器错误，尝试重试
                if attempt < max_retries - 1:
                    continue
            elif e.status_code == 429:
                # 速率限制，指数退避
                continue
            raise
            
        except openai.APIError as e:
            print(f"未知 API 错误: {e}")
            raise
```

### 5.3 常见错误代码列表

| 错误代码 | 含义 | 常见原因 |
|---------|------|--------|
| `invalid_request_error` | 请求格式错误 | 参数类型不符、缺少必需参数 |
| `invalid_value` | 参数值无效 | temperature 超出范围 (0-2) |
| `invalid_api_key` | API 密钥无效 | 密钥过期或错误 |
| `insufficient_quota` | 配额不足 | 已使用完所有 token 额度 |
| `model_not_found` | 模型不存在 | 使用了不支持的模型名称 |
| `context_length_exceeded` | 超出上下文长度 | 输入+输出超过模型限制 |
| `server_error` | 服务器内部错误 | OpenAI 服务异常 |

---

## 6. Model Context Protocol (MCP) 支持

### 6.1 MCP 基础概念

Model Context Protocol 是一个标准化协议，允许 LLM 通过定义的接口与外部系统进行交互。

**支持状态**：
- ✓ `gpt-5.2` 完全支持
- ✓ `gpt-5` 完全支持
- ✓ `gpt-4o` 完全支持
- ✗ `o3` 系列不支持

### 6.2 MCP 工具配置

```python
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

response = client.responses.create(
    model="gpt-5.2",
    input="查询用户 alice 的信息",
    stream=True,
    tools=[
        {
            "type": "mcp",
            "name": "user_management",
            "server": {
                "command": "python",
                "args": ["/path/to/user_mcp_server.py"]
            }
        }
    ],
    tool_choice="auto"  # 自动选择是否使用 MCP 工具
)

for event in response:
    if hasattr(event, 'type') and event.type == "response.mcp_call.in_progress":
        print(f"调用 MCP 工具...")
    elif hasattr(event, 'type') and event.type == "response.mcp_call.completed":
        print(f"MCP 工具调用完成: {event}")
    elif hasattr(event, 'delta'):
        print(event.delta, end="", flush=True)
```

### 6.3 MCP 事件流

| 事件类型 | 说明 |
|---------|------|
| `response.mcp_list_tools.in_progress` | 正在列出可用工具 |
| `response.mcp_list_tools.completed` | 工具列表获取完成 |
| `response.mcp_list_tools.failed` | 获取工具列表失败 |
| `response.mcp_call.in_progress` | 正在调用 MCP 工具 |
| `response.mcp_call.arguments.delta` | 工具参数流式传输 |
| `response.mcp_call.completed` | 工具调用完成 |
| `response.mcp_call.failed` | 工具调用失败 |

### 6.4 MCP 协议规范

```json
{
  "type": "mcp",
  "name": "tool_name",
  "server": {
    "command": "python",
    "args": ["path/to/server.py"],
    "env": {
      "API_KEY": "xxx"
    }
  },
  "tools": [
    {
      "name": "function_name",
      "description": "函数描述",
      "input_schema": {
        "type": "object",
        "properties": {
          "param": {
            "type": "string",
            "description": "参数描述"
          }
        },
        "required": ["param"]
      }
    }
  ]
}
```

---

## 7. 推理（Reasoning）能力配置

### 7.1 推理能力概述

| 模型 | 推理类型 | 预算范围 | 成本倍数 | 最佳场景 |
|-----|--------|---------|--------|--------|
| `o3` | `extended` | 1K-100K | 16-40x | 复杂问题求解 |
| `o3-mini` | `standard` | 1K-50K | 4-8x | 中等难度问题 |
| `gpt-5.2` | `extended` | 1K-10K | 2-4x | 逻辑推理 |
| `gpt-5` | `basic` | 1K-5K | 1.5-2x | 简单推理 |

### 7.2 推理配置方法

```python
# 方法1：基本推理配置
response = client.responses.create(
    model="o3",
    input="请证明勾股定理",
    reasoning={
        "type": "extended",  # 扩展推理模式
        "budget_tokens": 50000  # 分配 50K tokens 用于推理
    }
)

# 方法2：标准推理
response = client.responses.create(
    model="o3-mini",
    input="解决这个数学问题：2x + 3 = 11，求 x",
    reasoning={
        "type": "standard",
        "budget_tokens": 10000
    }
)

# 方法3：gpt-5.2 推理（注：预算较小）
response = client.responses.create(
    model="gpt-5.2",
    input="分析这个代码的问题",
    reasoning={
        "type": "extended",
        "budget_tokens": 5000
    }
)
```

### 7.3 处理推理输出

```python
def process_reasoning_response(response):
    """
    处理包含推理过程的响应
    """
    reasoning_blocks = []
    output_blocks = []
    
    # 非流式
    if hasattr(response, 'output'):
        for item in response.output:
            if hasattr(item, 'type'):
                if item.type == 'reasoning':
                    reasoning_blocks.append(item.content)
                elif item.type == 'output_text':
                    output_blocks.append(item.content)
    
    return {
        "reasoning": "\n".join(reasoning_blocks),
        "output": "\n".join(output_blocks)
    }

# 流式处理推理
def process_reasoning_stream(response):
    """
    流式处理推理响应
    """
    reasoning_text = ""
    final_output = ""
    
    for event in response:
        event_type = event.type if hasattr(event, 'type') else ""
        
        # 推理过程
        if "reasoning" in event_type and "delta" in event_type:
            if hasattr(event, 'delta'):
                reasoning_text += event.delta
                print(f"[推理] {event.delta}", end="", flush=True)
        
        # 最终输出
        elif "text" in event_type and "delta" in event_type:
            if hasattr(event, 'delta'):
                final_output += event.delta
                print(event.delta, end="", flush=True)
    
    return reasoning_text, final_output
```

### 7.4 推理使用指南

| 场景 | 推荐模型 | 推理类型 | 预算 | 说明 |
|-----|--------|--------|------|------|
| 数学问题 | `o3` | `extended` | 50K | 需要深度逻辑推理 |
| 代码调试 | `gpt-5.2` | `extended` | 5K | 中等复杂度代码分析 |
| 策略分析 | `o3-mini` | `standard` | 20K | 需要多步骤推理 |
| 常见问题 | `gpt-4o` | `basic` | 1K | 简单推理场景 |

---

## 8. 安全和合规要求

### 8.1 API 使用安全规范

#### 8.1.1 认证和授权

```python
# ✓ 正确做法：环境变量
import os
from openai import AzureOpenAI

api_key = os.getenv("AZURE_OPENAI_API_KEY")
endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

client = AzureOpenAI(
    api_key=api_key,
    api_version="2025-04-01-preview",
    azure_endpoint=endpoint
)

# ✗ 错误做法：硬编码密钥
# api_key = "sk-xxxxxxxxxxxx"  # 永远不要这样做！
```

#### 8.1.2 请求超时配置

```python
from openai import AzureOpenAI
import httpx

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com",
    timeout=30.0,  # 默认 10 分钟，这里设置为 30 秒
)

# 或针对单个请求
response = client.responses.create(
    model="gpt-5.2",
    input="您的输入",
    request_timeout=60.0
)
```

#### 8.1.3 重试配置

```python
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com",
    max_retries=3,  # 最多重试 3 次
)

# 自动重试的错误类型：
# - 408 Request Timeout
# - 409 Conflict
# - 429 Rate Limit
# - 5xx Server Errors
# - Connection Errors
```

### 8.2 数据安全和隐私

#### 8.2.1 数据保护

| 要求 | 实现 | 说明 |
|-----|------|------|
| **加密传输** | TLS 1.2+ | 所有 API 调用使用 HTTPS |
| **数据保留** | 零数据保留策略 | 可选配置，OpenAI 不使用数据训练 |
| **PII 处理** | 不上传敏感数据 | 避免上传个人隐私信息 |
| **合规认证** | SOC 2 Type II | OpenAI 通过安全审计 |

#### 8.2.2 企业级安全功能

```python
# 企业级客户可用功能：
ENTERPRISE_SECURITY_FEATURES = {
    "data_residency": "US/EU/SG",  # 数据驻留地
    "ip_whitelist": True,           # IP 白名单控制
    "mTLS": True,                   # 相互 TLS 认证
    "sso_mfa": True,                # 单点登录和多因素认证
    "baa": True,                    # 商业合作协议（HIPAA 兼容）
}
```

### 8.3 合规要求

#### 8.3.1 使用政策

**禁止的用途**：
- ✗ 非法活动协助
- ✗ 骚扰或骚扰他人
- ✗ 生成恶意软件
- ✗ 儿童保护法违规
- ✗ 违反知识产权
- ✗ 欺诈或欺骗

**必要的审查**：
- ✓ 个人助手和用途
- ✓ 商业应用
- ✓ 公共部门应用
- ✓ 研究应用

#### 8.3.2 常见合规标准

| 合规标准 | 适用范围 | OpenAI 支持 |
|---------|--------|-----------|
| **GDPR** | 欧盟数据保护 | ✓ 支持，数据驻留 EU |
| **HIPAA** | 医疗信息保护 | ✓ 支持（通过 BAA） |
| **SOC 2** | 系统安全控制 | ✓ Type II 认证 |
| **ISO 27001** | 信息安全管理 | ✓ 通过审计 |
| **FedRAMP** | 美国联邦标准 | ✓ 进行中 |

### 8.4 内容审核和安全

#### 8.4.1 内容过滤

```python
# Responses API 内置内容审核
# 自动检测和拒绝以下内容：
CONTENT_FILTERING = {
    "hate": "仇恨和骚扰内容",
    "self_harm": "自残或自杀内容",
    "sexual": "性内容",
    "violence": "暴力内容",
    "illegal": "非法活动协助"
}
```

#### 8.4.2 拒绝处理

```python
def handle_refusal(response):
    """
    处理模型拒绝的请求
    """
    for item in response.output:
        if hasattr(item, 'type') and item.type == 'refusal':
            print(f"⚠️  请求被拒绝: {item.content}")
            # 记录拒绝原因用于日志
            return False
    return True
```

### 8.5 审计和监控

#### 8.5.1 请求 ID 跟踪

```python
import logging

def log_response_request(response):
    """
    记录 API 请求以进行审计
    """
    request_id = response._request_id if hasattr(response, '_request_id') else "unknown"
    
    logging.info(f"""
        API 请求审计日志:
        - 请求 ID: {request_id}
        - 模型: {response.model}
        - 创建时间: {response.created}
        - 状态: {response.status}
        - Token 使用: {response.usage.total_tokens}
    """)
```

#### 8.5.2 使用量监控

```python
def track_usage(response):
    """
    跟踪 token 使用情况
    """
    usage = response.usage
    
    print(f"""
        Token 使用情况:
        - 输入 tokens: {usage.input_tokens}
        - 输出 tokens: {usage.output_tokens}
        - 总计: {usage.total_tokens}
        
        成本估算 (gpt-5.2):
        - 输入成本: ${usage.input_tokens * 0.001 / 1000:.4f}
        - 输出成本: ${usage.output_tokens * 0.004 / 1000:.4f}
        - 总成本: ${(usage.input_tokens * 0.001 + usage.output_tokens * 0.004) / 1000:.4f}
    """)
```

---

## 附录：快速参考

### API 版本历史

| 版本 | 发布日期 | 主要特性 |
|-----|---------|--------|
| `2025-04-01-preview` | 2025-04 | Responses API、MCP 支持、推理能力 |
| `2024-12-01-preview` | 2024-12 | 音频能力增强 |
| `2024-08-01-preview` | 2024-08 | Vision 能力 |

### Python SDK 版本要求

```
openai>=2.14.0
```

### 常用代码片段

#### 完整示例

```python
from openai import AzureOpenAI
import json

client = AzureOpenAI(
    api_key="your-api-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

# 完整的功能演示
response = client.responses.create(
    model="gpt-5.2",
    input="请用 3 个要点总结云计算的优势",
    stream=False,
    reasoning={
        "type": "extended",
        "budget_tokens": 5000
    },
    text={
        "verbosity": "medium",
        "format": {"type": "text"}
    }
)

# 输出结果
for item in response.output:
    if item.type == "output_text":
        print(f"回答: {item.content}")
    elif item.type == "reasoning":
        print(f"推理: {item.content}")

# 输出使用信息
print(f"\n总 Tokens: {response.usage.total_tokens}")
print(f"请求 ID: {response._request_id}")
```

---

**文档最后更新**: 2025-12-25  
**维护者**: OpenAI API 团队  
**许可证**: MIT

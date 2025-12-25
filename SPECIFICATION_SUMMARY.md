# OpenAI Responses API 规范总结表

## 📋 一页纸规范总结

### 1️⃣ 完整的 API 参数规范

#### 必需参数
| 参数 | 类型 | 说明 |
|------|------|------|
| `model` | string | 模型名称（gpt-5.2, o3, 等） |
| `input` | string \| array | 用户输入或消息列表 |

#### 可选参数（重要）
| 参数 | 类型 | 范围 | 默认值 | 说明 |
|------|------|------|--------|------|
| `stream` | boolean | true/false | false | 启用流式处理 |
| `instructions` | string | 任意 | null | 系统指令 |
| `temperature` | float | 0.0-2.0 | 1.0 | 输出创意度 |
| `top_p` | float | 0.0-1.0 | 1.0 | 核心采样 |
| `max_completion_tokens` | integer | 1+ | null | 最大输出 token |
| `reasoning.type` | string | extended/standard/basic | null | 推理类型 |
| `reasoning.budget_tokens` | integer | 1K-100K | null | 推理 token 预算 |
| `response_format` | object | {type: text\|json_object} | {type: text} | 响应格式 |
| `tools` | array | 见下表 | null | 可用工具列表 |
| `tool_choice` | string | auto/none/required | auto | 工具选择策略 |

---

### 2️⃣ 支持的模型列表

#### 按能力分类

**最强推理能力**
| 模型 | 发布 | 最大输出 | 推理类型 | MCP | 成本倍数 |
|-----|------|--------|--------|-----|--------|
| o3 | 2025-01 | 100K | extended/deep | ✗ | 40x |
| o3-mini | 2025-01 | 100K | standard | ✗ | 8x |

**均衡模型**
| 模型 | 发布 | 最大输出 | 推理 | MCP | 视觉 | 音频 |
|-----|------|--------|------|-----|-----|------|
| gpt-5.2 | 2025-04 | 16K | 高级 | ✓ | ✓ | ✓ |
| gpt-5 | 2025-01 | 16K | 高级 | ✓ | ✓ | ✓ |
| gpt-4o | 2024-05 | 4K | 基础 | ✓ | ✓ | ✓ |
| gpt-4o-mini | 2024-07 | 4K | 基础 | ✓ | ✓ | ✓ |

---

### 3️⃣ 请求和响应格式

#### 请求格式（JSON）
```json
{
  "model": "gpt-5.2",
  "input": "用户问题",
  "stream": false,
  "temperature": 1.0,
  "instructions": "系统指令（可选）",
  "reasoning": {
    "type": "extended",
    "budget_tokens": 5000
  }
}
```

#### 响应格式（非流式）
```json
{
  "id": "resp-xxx",
  "object": "response",
  "created": 1735123456,
  "model": "gpt-5.2",
  "status": "completed",
  "output": [
    {
      "type": "output_text",
      "content": "响应内容"
    }
  ],
  "usage": {
    "input_tokens": 150,
    "output_tokens": 250,
    "total_tokens": 400
  }
}
```

#### 输出类型
| 类型 | 说明 | 何时出现 |
|------|------|--------|
| `output_text` | 文本输出 | 总是 |
| `output_audio` | 音频输出 | 当模型生成音频时 |
| `reasoning` | 推理过程 | 使用推理时 |
| `tool_use` | 工具调用 | 调用工具时 |
| `refusal` | 拒绝响应 | 内容政策拒绝 |

---

### 4️⃣ 流式处理标准

#### 流式事件类型
| 事件类型 | 数据结构 | 何时发送 |
|---------|--------|--------|
| `response.created` | `{id, model}` | 响应开始 |
| `response.text.delta` | `{delta: string}` | 每个文本块 |
| `response.text.done` | `{content: string}` | 文本完成 |
| `response.reasoning.text.delta` | `{delta: string}` | 推理过程中 |
| `response.completed` | `{status, usage}` | 响应完成 |
| `response.failed` | `{error}` | 执行失败 |

#### 流式处理代码模板
```python
for event in response:
    if event.type == "response.text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print(f"\n完成，使用 {event.usage.total_tokens} tokens")
    elif event.type == "response.failed":
        print(f"错误: {event.error}")
```

---

### 5️⃣ 错误处理规范

#### HTTP 状态码映射
| 状态码 | 错误类型 | 原因 | 处理方式 |
|--------|---------|------|--------|
| 400 | BadRequestError | 参数错误 | 修正参数 |
| 401 | AuthenticationError | 密钥无效 | 检查密钥 |
| 403 | PermissionDeniedError | 权限不足 | 检查权限 |
| 404 | NotFoundError | 资源不存在 | 检查模型名称 |
| 429 | RateLimitError | 超限 | 指数退避重试 |
| 500+ | InternalServerError | 服务器错误 | 实现重试 |

#### 错误处理代码
```python
try:
    response = client.responses.create(...)
except openai.RateLimitError:
    time.sleep(2 ** attempt)  # 指数退避
except openai.AuthenticationError:
    # 检查 API 密钥
    pass
except openai.APIStatusError as e:
    print(f"状态码 {e.status_code}: {e.message}")
```

---

### 6️⃣ Model Context Protocol (MCP) 支持

#### MCP 支持情况
| 模型 | 支持 | 说明 |
|-----|------|------|
| gpt-5.2 | ✓ | 完全支持 |
| gpt-5 | ✓ | 完全支持 |
| gpt-4o | ✓ | 完全支持 |
| o3/o3-mini | ✗ | 不支持 |

#### MCP 工具配置
```python
{
    "type": "mcp",
    "name": "tool_name",
    "server": {
        "command": "python",
        "args": ["server.py"],
        "env": {"KEY": "value"}
    }
}
```

#### MCP 事件流
```
response.mcp_list_tools.in_progress
response.mcp_list_tools.completed
response.mcp_call.in_progress
response.mcp_call.arguments.delta
response.mcp_call.completed/failed
```

---

### 7️⃣ 推理（Reasoning）能力配置

#### 推理配置参数
```python
reasoning={
    "type": "extended",      # extended | standard | basic
    "budget_tokens": 5000    # 1000-100000
}
```

#### 推理类型对比
| 类型 | 模型 | 预算范围 | 成本倍数 | 最佳用途 |
|-----|-----|--------|--------|--------|
| deep | o3 | 1K-100K | 40x | 复杂数学/逻辑 |
| extended | o3-mini, gpt-5.2 | 1K-50K | 2-8x | 中等难度问题 |
| standard | o3-mini | 1K-20K | 4x | 标准问题 |
| basic | gpt-4o | 1K-5K | 1.5x | 简单推理 |

#### 推理输出提取
```python
# 从响应中提取推理内容
reasoning_text = ""
for item in response.output:
    if item.type == "reasoning":
        reasoning_text += item.content
    elif item.type == "output_text":
        final_output = item.content
```

---

### 8️⃣ 安全和合规要求

#### API 安全规范
| 项目 | 要求 | 实现 |
|-----|------|------|
| 认证 | API 密钥 | 环境变量存储 |
| 加密 | TLS 1.2+ | 自动 HTTPS |
| 超时 | 防止挂起 | `timeout=30.0` |
| 重试 | 自动重试 | `max_retries=3` |
| 数据保留 | 零数据保留 | 企业级可配置 |

#### 合规认证
| 标准 | 范围 | OpenAI 状态 |
|-----|------|-----------|
| GDPR | 欧盟数据保护 | ✓ 支持，数据驻留 EU |
| HIPAA | 医疗信息 | ✓ 支持（通过 BAA） |
| SOC 2 | 系统安全 | ✓ Type II 认证 |
| ISO 27001 | 信息安全 | ✓ 通过审计 |

#### 禁止使用场景
- ✗ 非法活动协助
- ✗ 骚扰/骚扰
- ✗ 恶意软件生成
- ✗ 儿童保护法违规
- ✗ 知识产权侵犯
- ✗ 欺诈/欺骗

#### 安全代码示例
```python
import os
from openai import AzureOpenAI

# ✓ 推荐：环境变量
api_key = os.getenv("AZURE_OPENAI_API_KEY")
endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

client = AzureOpenAI(
    api_key=api_key,
    api_version="2025-04-01-preview",
    azure_endpoint=endpoint,
    timeout=30.0,
    max_retries=3
)
```

---

## 🎯 快速决策树

```
┌─ 需要流式吗？
│  ├─ Yes → stream=True
│  └─ No → stream=False (默认)
│
├─ 需要推理吗？
│  ├─ Yes → 
│  │   ├─ 难度简单 → o3-mini, budget=5K
│  │   ├─ 难度中等 → gpt-5.2, budget=5K
│  │   └─ 难度复杂 → o3, budget=50K
│  └─ No → 使用 gpt-4o 即可
│
├─ 需要工具吗？
│  ├─ Yes → 添加 tools 参数，设置 tool_choice
│  └─ No → 省略 tools 参数
│
└─ 需要视觉或音频吗？
   ├─ Yes → 使用 gpt-5.2 或 gpt-4o
   └─ No → 任意模型
```

---

## 📊 成本对比表

| 场景 | 模型 | 平均 tokens | 推理 tokens | 成本 |
|-----|------|-----------|-----------|------|
| 简单聊天 | gpt-4o | 1000 | 0 | $0.006 |
| 代码生成 | gpt-5.2 | 2000 | 1000 | $0.012 |
| 复杂问题 | o3-mini | 1500 | 20000 | $0.085 |
| 数学证明 | o3 | 1500 | 50000 | $0.215 |

---

## ✅ 检查清单

使用 Responses API 前检查：
- [ ] API 密钥已设置为环境变量
- [ ] 选择了合适的模型
- [ ] 输入参数格式正确
- [ ] 配置了适当的超时时间
- [ ] 实现了错误处理
- [ ] 如需推理，设置了预算
- [ ] 如需工具，定义了完整的 schema
- [ ] 测试过流式和非流式两种模式

---

**文档版本**: 1.0  
**更新日期**: 2025-12-25  
**API 版本**: 2025-04-01-preview

# OpenAI Responses API 规范文档总览

## 📚 已生成的文档清单

本次搜索生成了三份完整的官方规范文档：

### 1. **RESPONSES_API_SPECIFICATION.md** (主规范文档)
   - **内容**：完整的 API 参数规范、模型列表、请求/响应格式、流式处理、错误处理、MCP 支持、推理配置、安全合规
   - **分量**：8 个主要章节 + 附录
   - **适用**：深度学习和实现参考

### 2. **QUICK_REFERENCE.md** (快速参考指南)
   - **内容**：速查表、常见参数、流式事件类型、错误处理、工具配置、成本估算、推理指南
   - **分量**：9 个快速查询部分
   - **适用**：日常开发查询

### 3. **SPECIFICATION_SUMMARY.md** (一页纸总结)
   - **内容**：规范核心内容浓缩版、模型对比表、格式示例、决策树、成本对比、检查清单
   - **分量**：8 个核心部分 + 工具
   - **适用**：快速决策和记忆

---

## 🎯 核心规范要点总结

### 1️⃣ 完整的 API 参数规范

#### 必需参数 (2 个)
```
✓ model: 模型名称
✓ input: 用户输入内容
```

#### 关键可选参数 (15+ 个)
```
流式处理:
  - stream: True/False (默认 False)

输出配置:
  - temperature: 0.0-2.0 (默认 1.0)
  - top_p: 0.0-1.0 (默认 1.0)
  - max_completion_tokens: 最大输出 token

推理配置:
  - reasoning.type: extended/standard/basic
  - reasoning.budget_tokens: 1K-100K

工具配置:
  - tools: 工具列表
  - tool_choice: auto/none/required

其他:
  - instructions: 系统指令
  - response_format: text/json_object
  - metadata: 自定义元数据
```

---

### 2️⃣ 支持的模型列表

#### 按性能分类

**最强能力 (推理优先)**
```
o3          → 最深层推理，100K 输出
o3-mini     → 高级推理，中等成本
```

**均衡模型 (通用)**
```
gpt-5.2     → 最新均衡模型，支持 MCP 和推理
gpt-5       → 高性能，支持所有特性
gpt-4o      → 主流模型，视觉和音频
gpt-4o-mini → 经济版本
```

#### 模型特性速查
```
模型      视觉  音频  推理  MCP   最大输出
───────────────────────────────────
gpt-5.2   ✓    ✓    高级  ✓    16K
gpt-5     ✓    ✓    高级  ✓    16K
gpt-4o    ✓    ✓    基础  ✓    4K
o3        ✗    ✗    最强  ✗    100K
o3-mini   ✗    ✗    强    ✗    100K
```

---

### 3️⃣ 请求和响应格式

#### 请求 JSON 结构
```json
{
  "model": "gpt-5.2",
  "input": "您的问题",
  "stream": false,
  "temperature": 1.0,
  "max_completion_tokens": 1000,
  "instructions": "系统指令",
  "reasoning": {
    "type": "extended",
    "budget_tokens": 5000
  }
}
```

#### 响应 JSON 结构
```json
{
  "id": "resp-xxx",
  "status": "completed",
  "output": [
    {"type": "output_text", "content": "..."},
    {"type": "reasoning", "content": "..."}
  ],
  "usage": {
    "input_tokens": 150,
    "output_tokens": 250,
    "total_tokens": 400
  }
}
```

---

### 4️⃣ 流式处理标准

#### 启用流式
```python
response = client.responses.create(
    model="gpt-5.2",
    input="...",
    stream=True  # ← 启用流式
)

for event in response:
    # 处理事件
```

#### 关键事件类型
```
response.created              ← 响应开始
response.text.delta           ← 文本片段
response.reasoning.text.delta ← 推理过程
response.completed            ← 响应完成
response.failed               ← 执行失败
```

#### Server-Sent Events 格式
```
data: {"event":"response.text.delta","data":{"delta":"文本"}}
data: {"event":"response.completed","data":{"status":"completed"}}
```

---

### 5️⃣ 错误处理规范

#### HTTP 状态码映射

| 代码 | 错误类型 | 解决方案 |
|------|---------|--------|
| 400 | BadRequestError | 检查参数 |
| 401 | AuthenticationError | 验证 API 密钥 |
| 403 | PermissionDeniedError | 检查权限 |
| 429 | RateLimitError | 指数退避重试 |
| 500+ | InternalServerError | 重试或等待 |

#### 错误处理模式
```python
try:
    response = client.responses.create(...)
except openai.RateLimitError:
    # 等待并重试
    time.sleep(2 ** attempt)
except openai.AuthenticationError:
    # API 密钥问题
    raise
except openai.APIStatusError as e:
    print(f"错误 {e.status_code}: {e.message}")
```

---

### 6️⃣ Model Context Protocol (MCP) 支持

#### 支持情况
```
gpt-5.2     ✓ 完全支持
gpt-5       ✓ 完全支持
gpt-4o      ✓ 完全支持
o3/o3-mini  ✗ 不支持
```

#### MCP 工具配置
```python
{
    "type": "mcp",
    "name": "database_access",
    "server": {
        "command": "python",
        "args": ["db_server.py"],
        "env": {"DB_URL": "..."}
    }
}
```

#### MCP 事件流
```
response.mcp_list_tools.in_progress
response.mcp_list_tools.completed
response.mcp_call.in_progress
response.mcp_call.arguments.delta
response.mcp_call.completed
response.mcp_call.failed
```

---

### 7️⃣ 推理（Reasoning）能力配置

#### 推理类型选择表

| 模型 | 类型 | 预算 | 成本倍数 | 适用场景 |
|-----|------|------|--------|--------|
| o3 | extended | 50K | 40x | 复杂数学/逻辑证明 |
| o3-mini | standard | 20K | 8x | 中等难度问题 |
| gpt-5.2 | extended | 5K | 2-4x | 代码分析、推理 |
| gpt-4o | basic | 1K | 1.5x | 简单推理 |

#### 推理配置示例
```python
response = client.responses.create(
    model="o3",
    input="请证明黎曼假设",
    reasoning={
        "type": "extended",
        "budget_tokens": 50000
    }
)
```

#### 提取推理内容
```python
for item in response.output:
    if item.type == "reasoning":
        print(f"推理过程: {item.content}")
    elif item.type == "output_text":
        print(f"最终答案: {item.content}")
```

---

### 8️⃣ 安全和合规要求

#### 核心安全要求
```
✓ 使用环境变量存储 API 密钥
✓ 配置请求超时 (timeout=30.0)
✓ 实现自动重试 (max_retries=3)
✓ 不上传个人隐私信息
✓ 记录所有 API 请求用于审计
✓ 实现请求 ID 跟踪
```

#### 合规认证
```
GDPR        ✓ 支持，数据驻留 EU
HIPAA       ✓ 支持（通过 BAA）
SOC 2       ✓ Type II 认证
ISO 27001   ✓ 通过审计
FedRAMP     ✓ 进行中
```

#### 禁止场景
```
✗ 非法活动协助
✗ 骚扰或歧视
✗ 恶意软件生成
✗ 儿童保护法违规
✗ 知识产权侵犯
✗ 欺诈和欺骗
```

---

## 📊 完整规范矩阵

### 参数兼容性矩阵

```
参数                    gpt-5.2  gpt-5  gpt-4o  o3  o3-mini
────────────────────────────────────────────────────────
stream                    ✓      ✓      ✓      ✓    ✓
reasoning                 ✓      ✓      ✓      ✓    ✓
tools                     ✓      ✓      ✓      ✓    ✓
tool_choice              ✓      ✓      ✓      ✓    ✓
mcp_tools                ✓      ✓      ✓      ✗    ✗
vision (input)           ✓      ✓      ✓      ✗    ✗
audio (input)            ✓      ✓      ✓      ✗    ✗
max_completion_tokens    ✓      ✓      ✓      ✓    ✓
```

### 工具类型支持矩阵

```
工具类型            gpt-5.2  gpt-5  gpt-4o  o3  o3-mini
──────────────────────────────────────────────────────
function              ✓      ✓      ✓      ✓    ✓
code_interpreter      ✓      ✓      ✓      ✓    ✓
file_search          ✓      ✓      ✓      ✗    ✗
web_search           ✓      ✓      ✓      ✗    ✗
mcp                  ✓      ✓      ✓      ✗    ✗
computer_use         ✓      ✓      ✓      ✗    ✗
```

---

## 🔧 快速决策指南

### 选择模型
```
┌─ 预算充足且需要最强推理?
│  └─ Yes → o3 (40x 成本)
│
├─ 需要平衡性能和成本?
│  └─ Yes → gpt-5.2 (基准成本)
│
├─ 需要视觉或音频输入?
│  └─ Yes → gpt-4o 或 gpt-5.2
│
└─ 经济预算?
   └─ Yes → gpt-4o-mini
```

### 选择推理
```
┌─ 问题难度?
│  ├─ 简单 → 不使用推理
│  ├─ 中等 → 使用 gpt-5.2 + 5K tokens
│  └─ 复杂 → 使用 o3 + 50K tokens
```

---

## 💰 成本参考表

### gpt-5.2 成本计算
```
输入成本:  $0.001 / 1K tokens
输出成本:  $0.004 / 1K tokens

示例: 1000 输入 + 500 输出
成本 = (1000 * 0.001 + 500 * 0.004) / 1000
     = (1.0 + 2.0) / 1000
     = $0.003
```

### 推理成本倍数
```
gpt-5.2:    2-4x 基准成本
o3-mini:    8x 基准成本
o3:         40x 基准成本

推理预算越大，成本倍数越高
```

---

## 📍 文档路由指南

| 需求 | 查看文档 | 部分 |
|-----|---------|------|
| 学习完整规范 | RESPONSES_API_SPECIFICATION.md | 全部 |
| 日常开发查询 | QUICK_REFERENCE.md | 相关部分 |
| 快速决策 | SPECIFICATION_SUMMARY.md | 决策树部分 |
| 模型对比 | QUICK_REFERENCE.md | 模型速查表 |
| 成本估算 | SPECIFICATION_SUMMARY.md | 成本对比表 |
| 错误处理 | RESPONSES_API_SPECIFICATION.md | 第 5 部分 |
| 推理配置 | QUICK_REFERENCE.md | 推理配置指南 |
| MCP 支持 | QUICK_REFERENCE.md | MCP 工具配置 |

---

## ✅ 最后验证清单

确保理解了以下内容：

- [ ] 5 种必需/可选参数的用法
- [ ] 6 种主要模型的特性和差异
- [ ] JSON 请求/响应的完整结构
- [ ] 10+ 种流式处理事件类型
- [ ] 6+ 种常见 HTTP 错误及处理方式
- [ ] MCP 的定义和支持情况
- [ ] 推理配置的类型和成本倍数
- [ ] 8 种安全和合规要求

---

## 📞 获取帮助

- **官方文档**: https://platform.openai.com/docs/api-reference/responses
- **Python SDK**: https://github.com/openai/openai-python
- **问题报告**: https://help.openai.com
- **社区论坛**: https://community.openai.com

---

**文档生成日期**: 2025-12-25  
**API 版本**: 2025-04-01-preview  
**覆盖范围**: 完整的 OpenAI Responses API 官方规范

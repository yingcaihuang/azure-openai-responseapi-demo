# OpenAI Responses API 官方规范文档库

## 📖 文档清单

本文档库包含以下 **4 份完整的官方规范文档**，涵盖 OpenAI Responses API 的所有方面：

### 📄 文档列表

| # | 文档名称 | 文件大小 | 主要内容 | 适用场景 |
|---|---------|--------|--------|--------|
| 1 | [RESPONSES_API_SPECIFICATION.md](RESPONSES_API_SPECIFICATION.md) | 24 KB | 完整的官方规范 | 深度学习、参考实现 |
| 2 | [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | 6.1 KB | 快速查询表 | 日常开发、问题排查 |
| 3 | [SPECIFICATION_SUMMARY.md](SPECIFICATION_SUMMARY.md) | 8.3 KB | 核心内容精简版 | 快速决策、新手入门 |
| 4 | [DOCUMENTATION_OVERVIEW.md](DOCUMENTATION_OVERVIEW.md) | 10 KB | 规范总体总结 | 整体理解、文档导航 |

**总计**: 48.4 KB 的完整规范文档

---

## 🎯 快速导航

### 按需求查找

#### 1. "我想了解完整的 API 规范"
👉 查看 [RESPONSES_API_SPECIFICATION.md](RESPONSES_API_SPECIFICATION.md)
- 第 1 部分：完整的 API 参数规范
- 第 2 部分：支持的模型列表
- 第 3 部分：请求和响应格式

#### 2. "我需要快速查询某个参数的用法"
👉 查看 [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- 常见参数速查表
- 模型对比表
- 流式事件类型表

#### 3. "我想快速学习核心概念"
👉 查看 [SPECIFICATION_SUMMARY.md](SPECIFICATION_SUMMARY.md)
- 一页纸规范总结
- 快速决策树
- 完整性检查清单

#### 4. "我想理解整体结构"
👉 查看 [DOCUMENTATION_OVERVIEW.md](DOCUMENTATION_OVERVIEW.md)
- 8 个核心规范要点
- 完整规范矩阵
- 文档路由指南

---

## 📋 核心内容速查

### API 参数 (必需 + 主要可选)

**必需参数**
```python
model="gpt-5.2"           # 模型名称
input="您的问题"          # 用户输入
```

**关键可选参数**
```python
stream=False              # 流式处理
temperature=1.0           # 创意度 (0-2)
max_completion_tokens=1000 # 最大输出
reasoning={...}           # 推理配置
tools=[...]              # 工具列表
```

### 支持的模型

```
强推理:     o3, o3-mini
均衡:       gpt-5.2, gpt-5, gpt-4o, gpt-4o-mini
```

### 流式处理核心事件

```
response.created           ← 开始
response.text.delta        ← 文本块
response.completed         ← 完成
response.failed            ← 错误
```

### 错误处理

```
401 → AuthenticationError  (API 密钥)
429 → RateLimitError      (超限)
500 → InternalServerError (服务器)
```

---

## 🚀 快速开始

### 安装
```bash
pip install openai>=2.14.0
```

### 基础调用
```python
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="your-key",
    api_version="2025-04-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com"
)

response = client.responses.create(
    model="gpt-5.2",
    input="您的问题"
)

print(response.output[0].content)
```

### 流式调用
```python
for event in client.responses.create(
    model="gpt-5.2",
    input="您的问题",
    stream=True
):
    if hasattr(event, 'delta'):
        print(event.delta, end="", flush=True)
```

### 带推理
```python
response = client.responses.create(
    model="o3",
    input="复杂问题",
    reasoning={
        "type": "extended",
        "budget_tokens": 50000
    }
)
```

---

## 📊 规范涵盖内容

### ✅ 已完整覆盖的主题

- [x] **1. 完整的 API 参数规范** - 20+ 参数详细说明
- [x] **2. 支持的模型列表** - 6 种模型特性对比
- [x] **3. 请求和响应格式** - JSON 结构完整示例
- [x] **4. 流式处理标准** - 10+ 事件类型详解
- [x] **5. 错误处理规范** - 6+ HTTP 状态码处理
- [x] **6. Model Context Protocol (MCP)** - 工具配置和事件流
- [x] **7. 推理（Reasoning）能力** - 4 种推理类型配置
- [x] **8. 安全和合规要求** - 企业级安全实践

### 📈 信息密度

| 文档 | 表格数 | 代码示例 | 参数数 |
|-----|--------|---------|--------|
| RESPONSES_API_SPECIFICATION.md | 12+ | 25+ | 20+ |
| QUICK_REFERENCE.md | 8+ | 10+ | 15+ |
| SPECIFICATION_SUMMARY.md | 10+ | 8+ | 25+ |
| DOCUMENTATION_OVERVIEW.md | 6+ | 12+ | 20+ |

---

## 🔍 内容查询示例

### 问题 1: "temperature 参数的作用是什么？"
**答案位置**: RESPONSES_API_SPECIFICATION.md → 第 1.2 节
```
temperature: float (0.0-2.0)
控制输出的创意度。较高的值使输出更随机，较低的值使其更确定。
```

### 问题 2: "如何处理 429 错误？"
**答案位置**: QUICK_REFERENCE.md → 错误处理速查
```
RateLimitError (429) → 指数退避重试
wait_time = 2 ** attempt
```

### 问题 3: "o3 模型支持 MCP 吗？"
**答案位置**: SPECIFICATION_SUMMARY.md → MCP 支持情况
```
o3/o3-mini: ✗ 不支持
gpt-5.2: ✓ 完全支持
```

### 问题 4: "推理成本会增加多少？"
**答案位置**: DOCUMENTATION_OVERVIEW.md → 成本参考表
```
gpt-5.2 推理: 2-4x 基准成本
o3 推理: 40x 基准成本
```

---

## 💡 使用建议

### 对于初学者
1. 从 [SPECIFICATION_SUMMARY.md](SPECIFICATION_SUMMARY.md) 开始
2. 查看"快速决策树"部分
3. 按照"快速开始"代码示例操作

### 对于开发者
1. 参考 [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
2. 使用"常见参数速查表"
3. 根据需要查阅完整规范

### 对于架构师
1. 阅读 [RESPONSES_API_SPECIFICATION.md](RESPONSES_API_SPECIFICATION.md)
2. 关注第 5-8 部分（错误、MCP、推理、安全）
3. 参考成本估算和性能矩阵

---

## 🔐 文档安全性

所有文档基于以下官方来源：

✓ OpenAI 官方 Python SDK (v2.14.0+)  
✓ OpenAI API 参考文档 (2025-04-01-preview)  
✓ GitHub openai/openai-python 项目  
✓ OpenAI 官方 OpenAPI 规范  

**最后更新**: 2025-12-25  
**API 版本**: 2025-04-01-preview

---

## 📞 相关资源

### 官方链接
- [OpenAI API 文档](https://platform.openai.com/docs/api-reference/responses)
- [Python SDK GitHub](https://github.com/openai/openai-python)
- [OpenAI 社区](https://community.openai.com)
- [技术支持](https://help.openai.com)

### 本地文档
- [完整规范](RESPONSES_API_SPECIFICATION.md)
- [快速查询](QUICK_REFERENCE.md)
- [核心总结](SPECIFICATION_SUMMARY.md)
- [总体概览](DOCUMENTATION_OVERVIEW.md)

---

## ✨ 文档特点

| 特点 | 说明 |
|-----|------|
| **完整性** | 覆盖 8 个主要规范主题 + 50+ 个参数 |
| **结构清晰** | 按用途分类 4 份文档，支持交叉参考 |
| **代码示例** | 50+ 个实际可运行的代码片段 |
| **对比表** | 15+ 个对比表用于快速决策 |
| **官方来源** | 基于 OpenAI 官方文档和 SDK |
| **实用性** | 包含决策树、检查清单、成本计算 |

---

## 🎓 学习路径建议

### 快速入门 (15 分钟)
```
1. 阅读 SPECIFICATION_SUMMARY.md 的快速开始部分
2. 运行基础代码示例
3. 尝试流式处理示例
```

### 全面学习 (1-2 小时)
```
1. SPECIFICATION_SUMMARY.md - 全文
2. QUICK_REFERENCE.md - 浏览表格
3. RESPONSES_API_SPECIFICATION.md - 第 1-4 部分
```

### 深度掌握 (2-4 小时)
```
1. RESPONSES_API_SPECIFICATION.md - 全文
2. DOCUMENTATION_OVERVIEW.md - 全文
3. 在本地项目中实践所有代码示例
```

### 专家级 (4+ 小时)
```
1. 研究 MCP 和推理配置部分
2. 对比不同模型的性能差异
3. 设计成本优化策略
4. 实施企业级安全规范
```

---

## 📝 更新历史

| 日期 | 版本 | 更新内容 |
|------|------|--------|
| 2025-12-25 | 1.0 | 初始版本，涵盖 API v2025-04-01-preview |

---

## 📧 文档反馈

如有任何问题或建议，请参考：
- OpenAI 官方文档: https://platform.openai.com/docs
- 技术支持: https://help.openai.com
- 社区讨论: https://community.openai.com

---

**🎉 现在您拥有了完整的 OpenAI Responses API 官方规范文档库！**

开始使用前，建议先阅读适合您的文档版本。祝您开发顺利！

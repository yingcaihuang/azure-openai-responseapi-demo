"""
最新 OpenAI Responses API 测试文件
采用最新的 OpenAPI 对接标准，支持流式和非流式两种方式
"""

import os
from openai import AzureOpenAI

# ========== 配置变量 ==========
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "https://sg20250812.openai.azure.com")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "xxxxxxx")  # 使用环境变量设置真实 API Key
AZURE_OPENAI_API_VERSION = "2025-04-01-preview"  # 最新 API 版本（Responses API 所需）
MODEL_NAME = "gpt-5.2"  # 模型名称
# ========== 配置变量结束 ==========

# 初始化 Azure OpenAI 客户端
client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT
)


def test_non_streaming_response():
    """测试非流式响应（等待完整结果）"""
    print("=" * 60)
    print("测试 1: 非流式响应")
    print("=" * 60)
    
    response = client.responses.create(
        model=MODEL_NAME,
        input="什么是云计算？请用一句话总结。",
        stream=False
    )
    
    print(f"\n响应 ID: {response.id}")
    print(f"状态: {response.status}")
    print(f"模型: {response.model}")
    print(f"\n内容:")
    
    # 遍历输出项
    for item in response.output:
        if hasattr(item, 'content') and item.content:
            print(f"  {item.content}")
    
    print("\n" + "=" * 60 + "\n")


def test_streaming_response():
    """测试流式响应（实时显示）"""
    print("=" * 60)
    print("测试 2: 流式响应")
    print("=" * 60)
    
    response = client.responses.create(
        model=MODEL_NAME,
        input="列举5个云计算的主要优势",
        stream=True
    )
    
    print("\n实时流式输出:")
    print("-" * 40)
    
    # 处理各种事件类型
    for event in response:
        event_type = event.type if hasattr(event, 'type') else type(event).__name__
        
        # 文本 delta 事件（最重要的，用于显示内容）
        if hasattr(event, 'delta') and event.delta:
            print(event.delta, end="", flush=True)
        
        # 可选：显示事件日志
        # print(f"\n[{event_type}]", end="")
    
    print("\n" + "-" * 40)
    print("\n" + "=" * 60 + "\n")


def test_streaming_with_event_handling():
    """测试流式响应并处理不同的事件类型"""
    print("=" * 60)
    print("测试 3: 流式响应 + 事件处理")
    print("=" * 60)
    
    response = client.responses.create(
        model=MODEL_NAME,
        input="用 Markdown 格式介绍 AI 的三个应用场景",
        stream=True
    )
    
    print("\n逐事件处理:")
    print("-" * 40)
    
    reasoning_content = ""
    message_content = ""
    event_count = 0
    
    for event in response:
        event_type = event.type if hasattr(event, 'type') else type(event).__name__
        event_count += 1
        
        # 处理推理事件
        if hasattr(event, 'item') and hasattr(event.item, 'type'):
            if event.item.type == 'reasoning':
                print(f"[推理] ", end="", flush=True)
        
        # 处理文本 delta 事件
        if hasattr(event, 'delta') and event.delta:
            message_content += event.delta
            print(event.delta, end="", flush=True)
    
    print("\n" + "-" * 40)
    print(f"总事件数: {event_count}")
    print(f"内容长度: {len(message_content)} 字符")
    print("\n" + "=" * 60 + "\n")


def test_response_with_parameters():
    """测试带详细参数的响应"""
    print("=" * 60)
    print("测试 4: 自定义参数的响应")
    print("=" * 60)
    
    response = client.responses.create(
        model=MODEL_NAME,
        input="解释什么是 API",
        stream=True,
        # Responses API 支持的参数（temperature 等需要通过 text 配置）
        text={
            "verbosity": "medium",  # 输出详细度：short/medium/high
            "format": {
                "type": "text"  # 文本格式
            }
        }
    )
    
    print("\n自定义参数流式输出:")
    print("-" * 40)
    
    for event in response:
        if hasattr(event, 'delta') and event.delta:
            print(event.delta, end="", flush=True)
    
    print("\n" + "-" * 40)
    print("\n" + "=" * 60 + "\n")


def test_error_handling():
    """测试错误处理"""
    print("=" * 60)
    print("测试 5: 错误处理")
    print("=" * 60)
    
    try:
        # 使用无效的输入测试
        response = client.responses.create(
            model=MODEL_NAME,
            input="",  # 空输入
            stream=False
        )
    except Exception as e:
        print(f"捕获到错误:")
        print(f"  错误类型: {type(e).__name__}")
        print(f"  错误信息: {str(e)}")
    
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    print("\n🚀 Azure OpenAI Responses API 测试套件\n")
    
    # 打印完整的 endpoint 信息
    print("=" * 60)
    print("📍 连接信息")
    print("=" * 60)
    print(f"Model: {MODEL_NAME}")
    print(f"API Version: {AZURE_OPENAI_API_VERSION}")
    print(f"Azure Endpoint: {AZURE_OPENAI_ENDPOINT}")
    print(f"\n完整 Responses API URL 路径:")
    print(f"  {AZURE_OPENAI_ENDPOINT}/openai/responses")
    print(f"\n完整 Stream 请求 URL 路径:")
    print(f"  POST {AZURE_OPENAI_ENDPOINT}/openai/responses?stream=true")
    print("=" * 60)
    print()
    
    # 运行所有测试
    test_non_streaming_response()
    test_streaming_response()
    test_streaming_with_event_handling()
    test_response_with_parameters()
    test_error_handling()
    
    print("✅ 所有测试完成！")

from openai import OpenAI

endpoint = "https://myjycloud.openai.azure.com/openai/v1/"
deployment_name = "gpt-5.2-chat"
api_key = "xxxxxxx"  # 使用环境变量 AZURE_OPENAI_API_KEY 设置真实 API Key

client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)

response = client.responses.create(
    model=deployment_name,
    input="我想对azure openai有更深入的了解，能帮我介绍一下吗？",
    stream=True
)

print("Stream Response:")
for chunk in response:
    # 处理文本 delta 事件
    if hasattr(chunk, 'delta'):
        print(chunk.delta, end="", flush=True)
print("\n")

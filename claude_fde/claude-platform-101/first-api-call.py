from anthropic import Anthropic

client = Anthropic(base_url="http://localhost:11434", api_key="ollama")

response = client.messages.create(
    model="qwen2.5-coder:7b",
    max_tokens=256,
    system="You are a terse senior code reviewer. Give feedback in one paragraph.",
    messages=[
        {"role": "user", "content": "Review this function:\ndef add(a, b):\n    return a - b"}
    ],
)

for block in response.content:
    if block.type == "text":
        print(block.text)

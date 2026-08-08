# %%
from anthropic import AnthropicBedrock

# Uses system AWS creds (~/.aws/credentials or AWS_* env vars)
client = AnthropicBedrock()

response = client.messages.create(
    model="us.anthropic.claude-haiku-4-5-20251001-v1:0",
    max_tokens=100,
    messages=[
        {
            "role": "user",
            "content": "Say Hello in one word",
        }
    ],
)
print(response.content[0].text)
# %%

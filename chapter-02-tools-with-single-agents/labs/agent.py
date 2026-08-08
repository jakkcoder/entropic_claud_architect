import json
from anthropic import AnthropicBedrock

tools = [
    {
        "name": "lookup_order",
        "description": (
            "Look up the order and its order id. "
            "Return current status, estimated delivery date, and carrier name. "
            "Use this when the customer asks where their order is and when it will arrive."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The numeric ORDER ID (eg. '4821')",
                }
            },
            "required": ["order_id"],
        },
    }
]


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Run a tool and return its result as a JSON string"""
    if tool_name == "lookup_order":
        order_id = tool_input.get("order_id", "")
        # Mock database lookup
        mock_orders = {
            "4821": {
                "order_id": "4821",
                "status": "In Transit",
                "estimated_delivery": "2026-08-12",
                "carrier": "UPS",
            },
            "7390": {
                "order_id": "7390",
                "status": "Delivered",
                "estimated_delivery": "2026-08-05",
                "carrier": "FedEx",
            },
        }
        result = mock_orders.get(
            order_id,
            {"error": f"Order {order_id} not found"},
        )
        return json.dumps(result)

    return json.dumps({"error": f"Unknown tool: {tool_name}"})


def run_agent(user_messages: str) -> str:
    messages = [{"role": "user", "content": user_messages}]

    MAX_ITERATIONS = 50
    iteration = 0
    client = AnthropicBedrock()

    while iteration < MAX_ITERATIONS:
        iteration += 1

        response = client.messages.create(
            model="us.anthropic.claude-haiku-4-5-20251001-v1:0",
            max_tokens=4096,
            messages=messages,
            tools=tools,
        )

        # -- EXIT CONDITION --------------------------
        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  -> calling tool: {block.name}({block.input})")
                    result = execute_tool(block.name, block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        }
                    )

            messages.append({"role": "user", "content": tool_results})
            continue

        return f"Unexpected stop reason: {response.stop_reason}"

    return "Max iterations reached"


if __name__ == "__main__":
    print("Running agent...")
    answer = run_agent("where is my order 7390 ?")
    print(f"\nFinal Answer: {answer}")

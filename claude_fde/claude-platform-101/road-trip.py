import json
import random

import anthropic

client = anthropic.Anthropic(
    base_url="http://localhost:11434",
    api_key="ollama",
)

weather_tool = {
    "name": "get_weather",
    "description": "Get the current weather for a city.",
    "input_schema": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "City name"}
        },
        "required": ["city"],
    },
}


def weather_calls_from_text(content, response_id):
    # Ollama can return consecutive JSON weather calls as plain text.
    if any(block.type != "text" for block in content):
        return []

    remaining = "\n".join(block.text for block in content).strip()
    decoder = json.JSONDecoder()
    calls = []
    while remaining:
        try:
            call, end = decoder.raw_decode(remaining)
        except json.JSONDecodeError:
            return []

        if not isinstance(call, dict) or call.keys() != {"name", "arguments"}:
            return []
        arguments = call["arguments"]
        if call["name"] != weather_tool["name"] or not isinstance(arguments, dict):
            return []
        if arguments.keys() != {"city"} or not isinstance(arguments["city"], str):
            return []

        calls.append(
            anthropic.types.ToolUseBlock(
                type="tool_use",
                id=f"toolu_{response_id}_{len(calls) + 1}",
                name=call["name"],
                input=arguments,
            )
        )
        remaining = remaining[end:].lstrip()

    return calls


messages = [
    {
        "role": "user",
        "content": "Plan a road trip out of San Francisco with two stops, "
                   "weighing weather and drive time.",
    }
]

while True:
    response = client.messages.create(
        model="qwen2.5-coder:7b",
        max_tokens=1024,
        system=(
            "San Francisco is the departure city. Use get_weather for the two stops "
            "after departure. After receiving both weather results, give the itinerary "
            "and explain how weather and drive time shaped it."
        ),
        tools=[weather_tool],
        messages=messages,
    )

    content = response.content
    stop_reason = response.stop_reason
    if stop_reason == "end_turn":
        weather_calls = weather_calls_from_text(content, response.id)
        if weather_calls:
            content = weather_calls
            stop_reason = "tool_use"

    for block in content:
        if block.type == "thinking":
            print(f"Thinking: {block.thinking}")
        elif block.type == "text":
            print(block.text)

    print(f"Stop reason: {stop_reason}")
    if stop_reason != "tool_use":
        break

    tool_results = []
    for block in content:
        if block.type == "tool_use":
            # Made-up weather. A real app would call a weather service.
            result = f"{random.randint(55, 85)}F, {random.choice(['sunny', 'cloudy', 'foggy', 'rainy'])}"
            print(f"Tool call: {block.name} {block.input} -> {result}")
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})

    # Replay the assistant's tool calls before sending their results.
    messages.append({"role": "assistant", "content": content})
    messages.append({"role": "user", "content": tool_results})

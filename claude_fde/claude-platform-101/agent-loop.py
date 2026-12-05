import json

import anthropic

client = anthropic.Anthropic(
    base_url="http://localhost:11434",
    api_key="ollama",
)

# The tools array tells Claude what's available:
# a name, a description, and a JSON schema for the inputs.
tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The city to get weather for",
                }
            },
            "required": ["city"],
        },
    }
]

# run_tool is just a hardcoded lookup.
# In a real app, this would hit your database, an API, whatever.
def run_tool(name, tool_input):
    if name == "get_weather":
        return f"Weather in {tool_input['city']}: 95F, sunny"
    raise ValueError(f"Unknown tool: {name}")


def weather_call_from_text(content, response_id):
    # Ollama can return this model's tool call as a plain JSON text block.
    if len(content) != 1 or content[0].type != "text":
        return None

    try:
        call = json.loads(content[0].text)
    except json.JSONDecodeError:
        return None

    if not isinstance(call, dict) or call.keys() != {"name", "arguments"}:
        return None
    arguments = call["arguments"]
    if call["name"] != "get_weather" or not isinstance(arguments, dict):
        return None
    if arguments.keys() != {"city"} or not isinstance(arguments["city"], str):
        return None

    return anthropic.types.ToolUseBlock(
        type="tool_use",
        id=f"toolu_{response_id}",
        name=call["name"],
        input=arguments,
    )


messages = [
    {"role": "user", "content": "What should I wear in Austin today?"}
]

# The agent loop. Each iteration sends messages to the model
# and switches on the response's stop reason.
while True:
    response = client.messages.create(
        model="qwen2.5-coder:7b",
        max_tokens=1024,
        system=(
            "Use get_weather to look up the weather before recommending what to wear. "
            "After receiving the weather result, answer the user in plain language."
        ),
        tools=tools,
        messages=messages,
    )

    content = response.content
    stop_reason = response.stop_reason
    # Specific to Ollama, inserts tool_use in place of end_turn
    if stop_reason == "end_turn":
        weather_call = weather_call_from_text(content, response.id)
        if weather_call is not None:
            content = [weather_call]
            stop_reason = "tool_use"

    print(f"Stop reason: {stop_reason}")

    if stop_reason == "end_turn":
        for block in content:
            if block.type == "text":
                print(block.text)
        break

    elif stop_reason == "tool_use":
        # Find the tool use blocks in the response and run each one.
        tool_results = []
        for block in content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                print(f"Tool call: {block.name} {block.input} -> {result}")
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )

        # Push the assistant's response and our tool results
        # back into messages, then loop again so the model can answer.
        messages.append({"role": "assistant", "content": content})
        messages.append({"role": "user", "content": tool_results})

    else:
        # Any other stop reason, such as max_tokens or refusal.
        # Nothing in messages has changed, so stop here. Looping
        # again would pay for the same request over and over.
        print(f"Stopped early: {stop_reason}")
        break

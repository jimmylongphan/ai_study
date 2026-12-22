import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    server_path = Path(__file__).resolve().with_name("weather_server.py")
    server_parameters = StdioServerParameters(
        command=sys.executable,  # Use the same Python and .venv as this client.
        args=[str(server_path)],
    )

    async with stdio_client(server_parameters) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # Discovery: the server supplies the name, description, and schema.
            tool_list = await session.list_tools()
            for tool in tool_list.tools:
                print(f"Discovered: {tool.name}")
                print(f"Description: {tool.description}")
                print(f"Required inputs: {tool.inputSchema.get('required', [])}")

            # Execution: the server runs get_weather and sends back its result.
            result = await session.call_tool(
                "get_weather",
                arguments={"city": "Palo Alto"},
            )
            for block in result.content:
                if block.type == "text":
                    label = "Tool error" if result.isError else "Tool result"
                    print(f"{label}: {block.text}")


if __name__ == "__main__":
    asyncio.run(main())
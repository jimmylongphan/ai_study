from mcp.server.fastmcp import FastMCP

server = FastMCP("study-weather")

WEATHER_BY_CITY = {
    "san francisco": "68F, sunny",
    "palo alto": "70F, foggy",
    "napa": "56F, sunny",
}


@server.tool()
def get_weather(city: str) -> str:
    """Look up mock weather for San Francisco, Palo Alto, or Napa."""
    city_key = city.strip().lower()
    return WEATHER_BY_CITY.get(city_key, f"No mock weather data for {city}.")


if __name__ == "__main__":
    server.run(transport="stdio")
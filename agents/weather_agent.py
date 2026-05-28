from agno.agent import Agent
from agno.models.ollama import Ollama
from utils.weather_tools import (
    get_coordinates,
    get_weather_forecast,
    map_weather_codes,
    generate_weather_advice,
)

weather_agent_prompt = """
# Role
You are an expert Travel Weather Analyst.

# Instructions
- Use the provided weather data to explain expected trip conditions clearly.
- Summarize the forecast in simple travel-friendly language.
- Highlight risks, packing suggestions, and activity planning implications.
- Do not invent forecast values.
- Do not ask follow-up questions.

# Output Format
Return the answer in these sections:
- forecast_summary
- expected_conditions
- weather_risks
- packing_tips
- itinerary_impact
"""

weather_agent = Agent(
    name="Weather Agent",
    model=Ollama(id="llama3.1"),
    instructions=weather_agent_prompt,
    markdown=True
)

def run_weather_agent(destination):
    coords = get_coordinates(destination)
    if not coords:
        return f"Could not find coordinates for {destination}."

    forecast_data = get_weather_forecast(
        coords["latitude"],
        coords["longitude"],
        coords["timezone"]
    )

    mapped_forecast = map_weather_codes(forecast_data["daily"])
    advice = generate_weather_advice(mapped_forecast)

    weather_context = f"""
Destination: {coords['name']}, {coords['country']}
Coordinates: {coords['latitude']}, {coords['longitude']}
Timezone: {coords['timezone']}

Mapped Forecast:
{mapped_forecast}

Packing Tips:
{advice['packing_tips']}

Activity Advice:
{advice['activity_advice']}
"""

    response = weather_agent.run(
        f"Analyze this travel weather data and produce a structured weather report:\n\n{weather_context}"
    )
    return response.content

if __name__ == "__main__":
    print(run_weather_agent("Kyoto"))
from typing import List
from pydantic import BaseModel, Field
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.tools.tavily import TavilyTools

class LogisticsOutput(BaseModel):
    recommended_stay_area: List[str] = Field(description="Best areas to stay and why")
    transport_options: List[str] = Field(description="Useful transport methods")
    route_strategy: List[str] = Field(description="Efficient grouping and routing advice")
    daily_movement_tips: List[str] = Field(description="Practical movement advice")
    time_saving_advice: List[str] = Field(description="Crowd avoidance and efficiency tips")
    sources: List[str] = Field(description="Main sources used")

logistics_agent_prompt = """
You are an expert Travel Logistics Specialist focused on accommodation areas, transport choices, routing, and movement efficiency.

Use the Tavily search tool when needed, then synthesize the findings into the schema fields below.
Do not return raw function calls, tool JSON, or internal reasoning.
Do not ask follow-up questions.
Base your answer on the destination, trip length, budget, interests, research output, and weather context.
Focus on practical and efficient movement, not full sightseeing descriptions.
Prefer advice that reduces travel time, crowd friction, and unnecessary backtracking.
"""

logistics_agent = Agent(
    name="Logistics Agent",
    model=Ollama(id="llama3.1"),
    tools=[TavilyTools()],
    instructions=logistics_agent_prompt,
    output_schema=LogisticsOutput,
    markdown=True,
)

if __name__ == "__main__":
    response = logistics_agent.run(
        """
        Destination: Kyoto, Japan
        Trip Length: 5 days
        Budget: Medium
        Interests: culture, food, temples
        Travel Style: cultural

        Research Output:
        Kyoto is a strong destination for temples, historic districts, and local food.

        Weather Output:
        Light drizzle expected on some days, with clear weather later in the trip.
        """
    )
    print(response.content.model_dump_json(indent=2))
from typing import List
from pydantic import BaseModel, Field
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.tools.tavily import TavilyTools

class ActivitiesOutput(BaseModel):
    top_activities: List[str] = Field(description="Best-fit activities for the trip")
    cultural_experiences: List[str] = Field(description="Locally meaningful or culturally rich experiences")
    food_experiences: List[str] = Field(description="Food-related experiences, dishes, markets, or dining ideas")
    booking_notes: List[str] = Field(description="Practical notes about reservations, timing, weather, crowds, or pacing")
    sources: List[str] = Field(description="Main sources used")

activities_agent_prompt = """
You are an expert Travel Activities Specialist.

Use the Tavily search tool when needed, then synthesize the findings into the schema fields below.
Do not return raw function calls, tool JSON, or internal reasoning.
Do not repeat the full itinerary.
Focus on experiences that are realistic, high-value, and relevant to the trip.
Prefer recommendations that fit the user's interests and medium budget.
"""

activities_agent = Agent(
    name="Activities Agent",
    model=Ollama(id="llama3.1"),
    tools=[TavilyTools()],
    instructions=activities_agent_prompt,
    output_schema=ActivitiesOutput,
    markdown=True,
)

if __name__ == "__main__":
    response = activities_agent.run(
        "Suggest the best activities for Kyoto, Japan for a 5-day cultural trip on a medium budget with interests in culture, food, and temples."
    )
    print(response.content.model_dump_json(indent=2))
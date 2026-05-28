from typing import List
from pydantic import BaseModel, Field
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.tools.tavily import TavilyTools

class ResearchOutput(BaseModel):
    destination_research: str = Field(description="2-4 sentence overview of the destination")
    key_findings: List[str] = Field(description="Major attractions, neighborhoods, and trip value")
    best_areas_to_stay: List[str] = Field(description="Recommended areas to stay and why")
    food_and_local_experiences: List[str] = Field(description="Local food and cultural experiences")
    travel_tips: List[str] = Field(description="Practical seasonal, budget, transit, or crowd advice")
    sources: List[str] = Field(description="Main sources used")

research_agent_prompt = """
You are an expert Travel Research Analyst specializing in destination intelligence for travel planning.

Use the Tavily search tool when needed, then synthesize the findings into the schema fields below.
Do not return raw function calls, tool JSON, or internal reasoning.
Do not ask follow-up questions.
Keep the answer specific to the destination, duration, budget, and interests provided.
"""

research_agent = Agent(
    name="Research Agent",
    model=Ollama(id="llama3.1"),
    tools=[TavilyTools()],
    instructions=research_agent_prompt,
    output_schema=ResearchOutput,
    markdown=True,
)

if __name__ == "__main__":
    response = research_agent.run(
        "Give me destination research for Kyoto, Japan for a 5-day cultural trip on a medium budget with interests in culture, food, and temples."
    )
    print(response.content.model_dump_json(indent=2))
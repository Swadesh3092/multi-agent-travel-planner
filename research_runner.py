# research_runner.py

from typing import List
from search_tools import research_destination_raw
from agents.research_agent import research_agent


def run_research_with_search(
    destination: str,
    trip_length_days: int,
    interests: List[str],
    budget: str,
):
    """
    Uses DuckDuckGo + BeautifulSoup (research_destination_raw)
    and then summarizes with the Research Agent.
    Returns a ResearchOutput Pydantic object.
    """
    sources = research_destination_raw(
        destination=destination,
        trip_length_days=trip_length_days,
        interests=interests,
        budget=budget,
        per_query_results=3,
    )

    context_chunks = []
    for s in sources[:8]:
        block = (
            f"Title: {s['title']}\n"
            f"URL: {s['url']}\n"
            f"Snippet: {s['snippet']}\n"
            f"Content: {s['full_text']}\n"
            "----\n"
        )
        context_chunks.append(block)

    context_text = "\n".join(context_chunks)

    prompt = f"""
You are an expert travel research analyst.

Using ONLY the information in the sources below, summarize key insights for:
Destination: {destination}
Trip length: {trip_length_days} days
Budget: {budget}
Interests: {', '.join(interests)}

Sources:
{context_text}
"""

    response = research_agent.run(prompt)
    return response.content  # ResearchOutput


if __name__ == "__main__":
    # Test run
    result = run_research_with_search(
        destination="Kyoto, Japan",
        trip_length_days=5,
        interests=["culture", "food", "temples"],
        budget="medium",
    )
    print("Destination research:", result.destination_research)
    print("Key findings:", result.key_findings)
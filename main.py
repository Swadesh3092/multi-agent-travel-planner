from typing import List

from research_runner import run_research_with_search
from agents.activities_agent import activities_agent
from agents.logistics_agent import logistics_agent
from agents.weather_agent import run_weather_agent
from agents.planner_agent import planner_agent


def build_itinerary(
    destination: str,
    trip_length_days: int,
    interests: List[str],
    budget: str,
    travel_style: str,
    notes: str = "",
):
    print("STEP 1: research...")
    research = run_research_with_search(
        destination=destination,
        trip_length_days=trip_length_days,
        interests=interests,
        budget=budget,
    )
    print("STEP 1 DONE")

    print("STEP 2: weather...")
    weather_report = run_weather_agent(destination)
    print("STEP 2 DONE")

    print("STEP 3: activities...")
    activities_prompt = (
        f"Suggest the best activities for {destination} for a {trip_length_days}-day "
        f"{travel_style} trip on a {budget} budget with interests in {', '.join(interests)}. "
        f"User notes: {notes}"
    )
    activities_response = activities_agent.run(activities_prompt)
    activities = activities_response.content
    print("STEP 3 DONE")

    print("STEP 4: logistics...")
    logistics_prompt = f"""
Destination: {destination}
Trip Length: {trip_length_days} days
Budget: {budget}
Interests: {', '.join(interests)}
Travel Style: {travel_style}
User notes: {notes}

Research Output:
{research.destination_research}

Weather Output:
{weather_report}
"""
    logistics_response = logistics_agent.run(logistics_prompt)
    logistics = logistics_response.content
    print("STEP 4 DONE")

    print("STEP 5: planner...")
    planner_prompt = f"""
Create a {trip_length_days}-day itinerary for {destination}.

Trip preferences:
- Budget: {budget}
- Interests: {', '.join(interests)}
- Travel style: {travel_style}
- User notes: {notes}

Destination research:
{research.destination_research}
Key findings: {research.key_findings}

Weather summary:
{weather_report}

Top activities:
{activities.top_activities}

Logistics and routing:
{logistics.recommended_stay_area}
{logistics.route_strategy}
"""
    planner_response = planner_agent.run(planner_prompt)
    itinerary_md = planner_response.content
    print("STEP 5 DONE")

    return itinerary_md, research, activities, logistics, weather_report
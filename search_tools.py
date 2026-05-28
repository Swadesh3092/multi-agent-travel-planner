# search_tools.py

from typing import List, Dict
from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0 Safari/537.36"
)


# 1) Generate search queries
def generate_search_queries(
    destination: str,
    trip_length_days: int,
    interests: List[str],
    budget: str,
) -> List[str]:
    """
    Build multiple focused queries for DuckDuckGo.
    """
    interests_str = ", ".join(interests) if interests else "travel"
    base = destination.strip()

    queries = [
        f"{base} {trip_length_days} day itinerary {interests_str}",
        f"best areas to stay in {base} for tourists",
        f"top things to do in {base} {interests_str}",
        f"{base} travel tips {budget} budget",
        f"{base} public transport guide for visitors",
    ]
    return queries


# 2) Fetch results from DuckDuckGo
def fetch_duckduckgo_results(
    query: str,
    max_results: int = 5,
) -> List[Dict]:
    """
    Use DuckDuckGo to get search results for a query.
    Returns a list of dicts: {title, url, snippet}.
    """
    results: List[Dict] = []

    # DDGS() is the official duckduckgo_search context manager.[web:15]
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append(
                {
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                }
            )

    return results


# 3) Enrich snippets with BeautifulSoup
def enrich_snippet_with_page(
    url: str,
    max_chars: int = 1500,
) -> str:
    """
    Download the page and extract readable text from <p> tags.
    """
    if not url:
        return ""

    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=8,
        )
        resp.raise_for_status()
    except Exception:
        # Network error, invalid URL, timeout, etc.
        return ""

    # Parse HTML and collect paragraph text.[web:12]
    soup = BeautifulSoup(resp.text, "html.parser")
    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]

    if not paragraphs:
        return ""

    text = " ".join(paragraphs)
    return text[:max_chars]


def enrich_results_with_content(results: List[Dict]) -> List[Dict]:
    """
    For each DuckDuckGo result, add 'full_text' scraped from the page.
    """
    enriched: List[Dict] = []

    for item in results:
        content = enrich_snippet_with_page(item["url"])
        enriched.append(
            {
                **item,
                "full_text": content,
            }
        )

    return enriched


# 4) Top-level helper to get raw research data
def research_destination_raw(
    destination: str,
    trip_length_days: int,
    interests: List[str],
    budget: str,
    per_query_results: int = 3,
) -> List[Dict]:
    """
    Run the full search pipeline.

    Returns a list of dicts with:
      - title
      - url
      - snippet
      - full_text

    You can pass this list into your Research Agent as context
    for summarization.
    """
    queries = generate_search_queries(
        destination=destination,
        trip_length_days=trip_length_days,
        interests=interests,
        budget=budget,
    )

    all_results: List[Dict] = []

    for q in queries:
        ddg_results = fetch_duckduckgo_results(
            query=q,
            max_results=per_query_results,
        )
        enriched = enrich_results_with_content(ddg_results)
        all_results.extend(enriched)

    return all_results


if __name__ == "__main__":
    # Simple manual test
    data = research_destination_raw(
        destination="Kyoto, Japan",
        trip_length_days=5,
        interests=["culture", "food", "temples"],
        budget="medium",
        per_query_results=2,
    )
    print(f"Fetched {len(data)} results")
    for item in data[:3]:
        print("Title:", item["title"])
        print("URL:", item["url"])
        print("Snippet:", item["snippet"])
        print("Full text sample:", item["full_text"][:200], "...")
        print("-" * 80)
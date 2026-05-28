from ddgs import DDGS
from bs4 import BeautifulSoup
import requests
import re

def clean_url(url):
    if not url:
        return ""
    match = re.search(r"\((https?://.*?)\)", url)
    if match:
        return match.group(1)
    return url


def generate_search_queries(destination, interests):
    queries = [
        f"{destination} travel guide",
        f"{destination} top attractions",
        f"{destination} {' '.join(interests)} experiences"
    ]
    return queries

def search_duckduckgo(query, max_results=5):
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=max_results))
    return results
import time

def fetch_page_text(url):
    try:
        time.sleep(1)

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            }
        )

        if response.status_code == 429:
            return f"Skipped {url}: Too Many Requests (429)"
        if response.status_code != 200:
            return f"Skipped {url}: HTTP {response.status_code}"

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        text = " ".join(soup.stripped_strings)
        return text[:3000]

    except requests.exceptions.Timeout:
        return f"Skipped {url}: Request timed out"
    except Exception as e:
        return f"Error fetching {url}: {e}"

def enrich_results(results):
    enriched = []
    for result in results:
        url = clean_url(result.get("href") or result.get("url"))
        body = fetch_page_text(url) if url else ""

        enriched.append({
            "title": result.get("title", ""),
            "snippet": result.get("body", "") or result.get("snippet", ""),
            "url": url,
            "content": body
        })
    return enriched


def produce_research_summary(enriched_results):
    summary = []
    for item in enriched_results:
        summary.append(
            f"Title: {item['title']}\n"
            f"Snippet: {item['snippet']}\n"
            f"URL: {item['url']}\n"
            f"Content Preview: {item['content'][:500]}\n"
        )
    return "\n---\n".join(summary)



if __name__ == "__main__":
    destination = "Kyoto, Japan"
    interests = ["culture", "food", "temples"]

    queries = generate_search_queries(destination, interests)

    all_results = []
    for query in queries:
        results = search_duckduckgo(query, max_results=3)
        enriched = enrich_results(results)
        all_results.extend(enriched)

    clean_results = [
        item for item in all_results
        if item["content"]
        and not item["content"].startswith("Skipped")
        and not item["content"].startswith("Error fetching")
        and "Too Many Requests" not in item["content"]
        and "Just a moment" not in item["content"]
    ]

    summary = produce_research_summary(clean_results)
    print(summary)
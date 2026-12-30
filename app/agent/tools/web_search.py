import httpx
from langchain_core.tools import tool

from app.core.config import get_settings


@tool
def google_search(query: str) -> str:
    """Search Google for current information, news, or facts you don't know.
    Returns the top results with title, snippet, and link."""
    api_key = get_settings().serper_api_key.get_secret_value()
    try:
        response = httpx.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": query, "num": 5},
            timeout=10,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        return f"Search failed: {exc}"

    results = response.json().get("organic", [])[:5]
    if not results:
        return "No results found."
    return "\n\n".join(
        f"{r.get('title')}\n{r.get('snippet')}\n{r.get('link')}" for r in results
    )

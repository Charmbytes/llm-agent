"""Real web search via DuckDuckGo (free, no API key required)."""

from langchain_core.tools import tool


@tool
def web_search(query: str) -> str:
    """Search the web for a query and return a summary of the top results.
    Use this for facts, current events, or anything you don't already know."""
    try:
        from duckduckgo_search import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=4))
        if not results:
            return f"No results found for '{query}'."
        return "\n".join(f"• {r['title']}: {r['body']}" for r in results)
    except Exception as e:
        return f"Search error: {e}"


WEB_SEARCH_TOOLS = [web_search]

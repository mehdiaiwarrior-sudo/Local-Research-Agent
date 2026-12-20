from ddgs import DDGS
from langchain_core.tools import tool


@tool
def search_web(query: str, max_results: int = 8) -> list[dict]:
    """جستجوی وب با DuckDuckGo. خروجی: {title, url, snippet, source}"""
    results = []
    try:
        with DDGS() as ddgs:
            for item in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", ""),
                    "source": "web",
                })
    except Exception as e:
        return [{"error": str(e), "source": "web"}]
    return results
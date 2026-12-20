import httpx
import trafilatura
from langchain_core.tools import tool


@tool
def fetch_url(url: str, max_chars: int = 12000) -> dict:
    """دانلود و استخراج متن اصلی یک صفحهٔ وب."""
    headers = {"User-Agent": "Mozilla/5.0 (ResearchAgent/1.0)"}
    try:
        with httpx.Client(timeout=20, follow_redirects=True) as client:
            r = client.get(url, headers=headers)
            r.raise_for_status()
            html = r.text
    except Exception as e:
        return {"url": url, "error": str(e), "content": ""}

    text = trafilatura.extract(html) or ""
    return {"url": url, "content": text[:max_chars], "source": "web"}
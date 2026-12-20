import arxiv
from langchain_core.tools import tool


@tool
def search_arxiv(query: str, max_results: int = 8) -> list[dict]:
    """جستجوی مقالات arXiv. خروجی: لیستی از {title, authors, abstract, url, pdf_url, source}"""
    client = arxiv.Client(page_size=20, delay_seconds=3.0, num_retries=3)
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )
    out = []
    for paper in client.results(search):
        out.append({
            "title": paper.title,
            "authors": [a.name for a in paper.authors][:5],
            "abstract": paper.summary,
            "url": paper.entry_id,
            "pdf_url": paper.pdf_url,
            "published": paper.published.isoformat() if paper.published else None,
            "source": "arxiv",
        })
    return out
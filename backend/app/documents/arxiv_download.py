from urllib.parse import urlparse
from pathlib import Path
import httpx
from app.config import settings
from app.documents.parser import parse_pdf
from app.documents.chunker import chunk_text
from app.memory.vector_store import add_chunks, get_client


def _extract_arxiv_id(pdf_url: str) -> str:
    """Extract arxiv ID like '2506.06962v3' from URL."""
    if not pdf_url:
        return ""
    parsed = urlparse(pdf_url)
    return parsed.path.rstrip("/").split("/")[-1]


def _is_indexed_in_qdrant(source_id: str) -> bool:
    """Check if any point with this source_id exists in Qdrant."""
    client = get_client()
    if not client.collection_exists(settings.qdrant_collection):
        return False
    from qdrant_client.models import Filter, FieldCondition, MatchValue
    try:
        flt = Filter(
            must=[FieldCondition(key="source_id", match=MatchValue(value=source_id))]
        )
        points, _ = client.scroll(
            collection_name=settings.qdrant_collection,
            scroll_filter=flt,
            limit=1,
        )
        return len(points) > 0
    except Exception:
        return False


def is_arxiv_indexed(pdf_url: str) -> bool:
    """Check if this arxiv paper is already in Qdrant."""
    arxiv_id = _extract_arxiv_id(pdf_url)
    if not arxiv_id:
        return False
    return _is_indexed_in_qdrant(f"arxiv:{arxiv_id}")


def download_and_index_arxiv(pdf_url: str, title: str = "") -> dict:
    """
    Download an arXiv PDF, parse it, chunk it, and index in Qdrant.

    Returns dict with:
        status: "indexed" | "skipped" | "failed"
        arxiv_id: str
        chunks, chars, title (only if indexed)
        error (only if failed)
    """
    arxiv_id = _extract_arxiv_id(pdf_url)
    if not arxiv_id:
        return {"status": "failed", "arxiv_id": "", "error": "invalid pdf_url"}

    if is_arxiv_indexed(pdf_url):
        return {"status": "skipped", "arxiv_id": arxiv_id, "reason": "already indexed"}

    # Download PDF
    try:
        with httpx.Client(timeout=30, follow_redirects=True) as client:
            r = client.get(
                pdf_url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; ResearchAgent/1.0)"},
            )
            r.raise_for_status()
            pdf_bytes = r.content
    except Exception as e:
        return {"status": "failed", "arxiv_id": arxiv_id, "error": f"download: {e}"}

    if len(pdf_bytes) < 1000 or not pdf_bytes.startswith(b"%PDF"):
        return {"status": "failed", "arxiv_id": arxiv_id, "error": "not a valid PDF"}

    # Save PDF to disk
    safe_id = arxiv_id.replace("/", "_")
    pdf_path = Path(settings.uploads_dir) / f"arxiv_{safe_id}.pdf"
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        pdf_path.write_bytes(pdf_bytes)
    except Exception as e:
        return {"status": "failed", "arxiv_id": arxiv_id, "error": f"save: {e}"}

    # Parse text
    try:
        text = parse_pdf(pdf_path)
    except Exception as e:
        return {"status": "failed", "arxiv_id": arxiv_id, "error": f"parse: {e}"}

    if not text.strip():
        return {"status": "failed", "arxiv_id": arxiv_id, "error": "empty text"}

    # Chunk + index
    chunks = chunk_text(text)
    if not chunks:
        return {"status": "failed", "arxiv_id": arxiv_id, "error": "no chunks"}

    try:
        n = add_chunks(
            chunks,
            source_id=f"arxiv:{arxiv_id}",
            metadata={
                "filename": f"arxiv_{safe_id}.pdf",
                "source_type": "research_auto",
                "arxiv_id": arxiv_id,
                "title": title,
            },
        )
    except Exception as e:
        return {"status": "failed", "arxiv_id": arxiv_id, "error": f"index: {e}"}

    return {
        "status": "indexed",
        "arxiv_id": arxiv_id,
        "chunks": n,
        "chars": len(text),
        "title": title,
    }
import httpx
from app.config import settings

BATCH_SIZE = 32


def embed_texts(texts: list[str], batch_size: int = BATCH_SIZE) -> list[list[float]]:
    """embedding از طریق Ollama با بچ‌بندی برای جلوگیری از timeout."""
    if not texts:
        return []

    all_vectors: list[list[float]] = []
    with httpx.Client(timeout=300) as client:
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            r = client.post(
                f"{settings.ollama_base_url}/api/embed",
                json={"model": settings.embedding_model, "input": batch},
            )
            r.raise_for_status()
            all_vectors.extend(r.json()["embeddings"])

    return all_vectors


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]
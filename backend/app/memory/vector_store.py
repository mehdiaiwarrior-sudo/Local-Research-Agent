import uuid
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.config import settings
from app.memory.embeddings import embed_texts

_client: QdrantClient | None = None


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        Path(settings.qdrant_path).mkdir(parents=True, exist_ok=True)
        _client = QdrantClient(path=settings.qdrant_path)
    return _client


def ensure_collection(dim: int):
    client = get_client()
    if not client.collection_exists(settings.qdrant_collection):
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
        )


def add_chunks(chunks: list[dict], source_id: str, metadata: dict) -> int:
    texts = [c["text"] for c in chunks]
    vectors = embed_texts(texts)
    ensure_collection(dim=len(vectors[0]))
    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=vec,
            payload={
                "text": c["text"],
                "heading": c.get("heading", ""),
                "source_id": source_id,
                **metadata,
            },
        )
        for c, vec in zip(chunks, vectors)
    ]
    get_client().upsert(
        collection_name=settings.qdrant_collection, points=points
    )
    return len(points)


def search_memory(query: str, top_k: int = 6) -> list[dict]:
    client = get_client()
    if not client.collection_exists(settings.qdrant_collection):
        return []
    vec = embed_texts([query])[0]
    hits = client.query_points(
        collection_name=settings.qdrant_collection,
        query=vec,
        limit=top_k,
    ).points
    return [{"score": h.score, **(h.payload or {})} for h in hits]
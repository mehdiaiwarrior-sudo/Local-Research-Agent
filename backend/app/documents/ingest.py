import hashlib
from pathlib import Path
from app.documents.parser import parse_document
from app.documents.chunker import chunk_text
from app.memory.vector_store import add_chunks


def ingest_file(path: str | Path, source_type: str = "upload") -> dict:
    path = Path(path)
    parsed = parse_document(path)
    text = parsed["markdown"]
    source_id = hashlib.sha256(text.encode()).hexdigest()[:16]
    chunks = chunk_text(text)
    n = add_chunks(
        chunks,
        source_id=source_id,
        metadata={
            "filename": path.name,
            "source_type": source_type,
            "source_id": source_id,
        },
    )
    return {
        "source_id": source_id,
        "filename": path.name,
        "chunks": n,
        "chars": len(text),
    }
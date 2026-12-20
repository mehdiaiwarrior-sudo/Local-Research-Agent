import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, File, UploadFile, HTTPException
from app.documents.ingest import ingest_file
from app.config import settings
from app.memory.vector_store import search_memory, get_client

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="filename is required")
    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".pdf", ".docx", ".md", ".txt"):
        raise HTTPException(status_code=400, detail=f"unsupported file type: {suffix}")

    dest = Path(settings.uploads_dir) / f"{uuid.uuid4().hex}_{file.filename}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        result = ingest_file(dest, source_type="upload")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ingest failed: {e}")

    return result


@router.get("/search")
def search_documents(q: str, top_k: int = 6):
    hits = search_memory(q, top_k=top_k)
    return {
        "query": q,
        "results": [
            {
                "score": h.get("score", 0.0),
                "text": (h.get("text") or "")[:400],
                "filename": h.get("filename", ""),
                "source_type": h.get("source_type", ""),
                "source_id": h.get("source_id", ""),
            }
            for h in hits
        ],
    }


@router.get("/list")
def list_documents():
    """لیست تمام اسناد ذخیره‌شده در حافظهٔ برداری."""
    client = get_client()
    if not client.collection_exists(settings.qdrant_collection):
        return {"documents": [], "total": 0}

    # scroll همهٔ pointها رو می‌گیریم (با limit بالا)
    all_points = []
    offset = None
    while True:
        points, offset = client.scroll(
            collection_name=settings.qdrant_collection,
            limit=500,
            offset=offset,
            with_payload=True,
        )
        all_points.extend(points)
        if offset is None:
            break

    # گروه‌بندی بر اساس source_id
    docs: dict[str, dict] = {}
    for p in all_points:
        payload = p.payload or {}
        sid = payload.get("source_id")
        if not sid:
            continue
        if sid not in docs:
            docs[sid] = {
                "source_id": sid,
                "filename": payload.get("filename", ""),
                "source_type": payload.get("source_type", ""),
                "chunks": 0,
                "preview": "",
            }
        docs[sid]["chunks"] += 1
        if not docs[sid]["preview"]:
            docs[sid]["preview"] = (payload.get("text") or "")[:180]

    return {"documents": list(docs.values()), "total": len(docs)}
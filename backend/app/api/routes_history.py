from fastapi import APIRouter, HTTPException
from app.memory.history import init_db, list_researches, get_research, delete_research

router = APIRouter()
init_db()


@router.get("")
@router.get("/")
def list_all(limit: int = 50):
    return {"researches": list_researches(limit=limit)}


@router.get("/{research_id}")
def get_one(research_id: str):
    r = get_research(research_id)
    if not r:
        raise HTTPException(status_code=404, detail="research not found")
    return r


@router.delete("/{research_id}")
def remove(research_id: str):
    if not delete_research(research_id):
        raise HTTPException(status_code=404, detail="research not found")
    return {"deleted": research_id}
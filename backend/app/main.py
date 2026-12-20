from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes_research, routes_documents, routes_reports, routes_history

app = FastAPI(title="Research Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_research.router, prefix="/research", tags=["research"])
app.include_router(routes_documents.router, prefix="/documents", tags=["documents"])
app.include_router(routes_reports.router, prefix="/reports", tags=["reports"])
app.include_router(routes_history.router, prefix="/history", tags=["history"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {
        "name": "Research Agent API",
        "docs": "/docs",
        "health": "/health",
    }
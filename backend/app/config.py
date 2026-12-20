from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"
    embedding_model: str = "nomic-embed-text"
    llm_temperature: float = 0.2
    llm_num_ctx: int = 8192

    qdrant_path: str = "../data/qdrant"
    qdrant_collection: str = "research_memory"

    uploads_dir: str = "../data/uploads"
    reports_dir: str = "../data/reports"
    history_db: str = "../data/history.db"

    max_research_loops: int = 4
    max_sources_per_loop: int = 6

    auto_download_arxiv: bool = True
    max_arxiv_downloads_per_research: int = 2

    def ensure_dirs(self) -> None:
        for p in (self.qdrant_path, self.uploads_dir, self.reports_dir):
            Path(p).mkdir(parents=True, exist_ok=True)
        Path(self.history_db).parent.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_dirs()
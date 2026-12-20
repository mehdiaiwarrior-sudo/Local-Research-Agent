from functools import lru_cache
from langchain_ollama import ChatOllama
from app.config import settings


@lru_cache
def get_llm(temperature: float | None = None, num_ctx: int | None = None) -> ChatOllama:
    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=settings.llm_temperature if temperature is None else temperature,
        num_ctx=num_ctx or settings.llm_num_ctx,
    )


@lru_cache
def get_json_llm() -> ChatOllama:
    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0.0,
        num_ctx=settings.llm_num_ctx,
    )
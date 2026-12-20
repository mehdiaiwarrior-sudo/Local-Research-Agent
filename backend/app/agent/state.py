from typing import TypedDict, Annotated
import operator


class ResearchState(TypedDict):
    topic: str
    plan: list[str]
    queries: list[str]
    sources: Annotated[list[dict], operator.add]
    summaries: Annotated[list[dict], operator.add]
    iteration: int
    max_iterations: int
    gaps: list[str]
    report: str
    critique: str
    done: bool
import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from app.agent.graph import build_research_graph
from app.config import settings
from app.memory.history import init_db, save_research

router = APIRouter()
graph = build_research_graph()
init_db()


class ResearchRequest(BaseModel):
    topic: str
    max_iterations: int | None = None


def _initial_state(topic: str, max_iterations: int) -> dict:
    return {
        "topic": topic,
        "plan": [],
        "queries": [],
        "sources": [],
        "summaries": [],
        "iteration": 0,
        "max_iterations": max_iterations,
        "gaps": [],
        "report": "",
        "critique": "",
        "done": False,
    }


def _safe_payload(payload: dict) -> dict:
    safe = {}
    for k, v in payload.items():
        if k == "sources":
            safe[k] = [
                {"title": s.get("title", ""), "url": s.get("url", ""), "source": s.get("source", "")}
                for s in (v or [])
            ]
        elif k == "summaries":
            safe[k] = [
                {
                    "title": s.get("title", ""),
                    "url": s.get("url", ""),
                    "summary": s.get("summary", "")[:400],
                }
                for s in (v or [])
            ]
        else:
            safe[k] = v
    return safe


def _persist(thread_id: str, topic: str, final_state: dict) -> None:
    try:
        save_research(
            research_id=thread_id,
            topic=topic,
            report=final_state.get("report", ""),
            plan=final_state.get("plan", []),
            sources=final_state.get("summaries", []),
            critique=final_state.get("critique", ""),
            iterations=final_state.get("iteration", 0),
        )
    except Exception:
        pass


@router.post("/run")
async def run_research(req: ResearchRequest):
    max_iter = req.max_iterations or settings.max_research_loops
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    initial = _initial_state(req.topic, max_iter)

    async for _event in graph.astream(initial, config=config):
        pass

    final_state = graph.get_state(config).values
    _persist(thread_id, req.topic, final_state)

    return {
        "thread_id": thread_id,
        "report": final_state.get("report", ""),
        "plan": final_state.get("plan", []),
        "sources": [
            {"title": s.get("title", ""), "url": s.get("url", ""), "summary": s.get("summary", "")}
            for s in final_state.get("summaries", [])
        ],
        "critique": final_state.get("critique", ""),
        "iterations": final_state.get("iteration", 0),
    }


@router.websocket("/ws")
async def research_ws(ws: WebSocket):
    await ws.accept()
    thread_id = str(uuid.uuid4())
    try:
        data = await ws.receive_json()
        topic = (data.get("topic") or "").strip()
        max_iter = int(data.get("max_iterations") or settings.max_research_loops)

        if not topic:
            await ws.send_json({"node": "error", "payload": {"message": "topic is required"}})
            await ws.close()
            return

        config = {"configurable": {"thread_id": thread_id}}
        initial = _initial_state(topic, max_iter)

        await ws.send_json({
            "node": "start",
            "payload": {"topic": topic, "thread_id": thread_id, "max_iterations": max_iter},
        })

        async for event in graph.astream(initial, config=config):
            for node_name, payload in event.items():
                await ws.send_json({
                    "node": node_name,
                    "payload": _safe_payload(payload or {}),
                })

        final_state = graph.get_state(config).values
        _persist(thread_id, topic, final_state)

        await ws.send_json({
            "node": "complete",
            "payload": {
                "thread_id": thread_id,
                "report": final_state.get("report", ""),
                "critique": final_state.get("critique", ""),
                "iterations": final_state.get("iteration", 0),
                "sources_count": len(final_state.get("summaries", [])),
            },
        })
    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await ws.send_json({"node": "error", "payload": {"message": str(e)}})
        except Exception:
            pass
    finally:
        try:
            await ws.close()
        except Exception:
            pass
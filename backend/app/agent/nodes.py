import hashlib
import json
from app.llm import get_llm, get_json_llm
from app.agent.state import ResearchState
from app.agent.prompts import (
    PLANNER_PROMPT,
    QUERY_PROMPT,
    SUMMARIZER_PROMPT,
    REFLECT_PROMPT,
    WRITER_PROMPT,
    CRITIC_PROMPT,
)
from app.tools.arxiv_search import search_arxiv
from app.tools.web_search import search_web
from app.tools.fetch_url import fetch_url
from app.config import settings


def _strip_thinking(text: str) -> str:
    if "</think>" in text:
        text = text.split("</think>", 1)[-1]
    return text.strip()


def _parse_json_list(text: str, key: str) -> list:
    text = _strip_thinking(text)
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end <= start:
        return []
    try:
        data = json.loads(text[start:end])
        result = data.get(key, [])
        return result if isinstance(result, list) else []
    except json.JSONDecodeError:
        return []


def _parse_json_dict(text: str) -> dict:
    text = _strip_thinking(text)
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end <= start:
        return {}
    try:
        return json.loads(text[start:end])
    except json.JSONDecodeError:
        return {}


def _source_priority(s: dict) -> int:
    t = s.get("source", "")
    if t == "memory":
        return 0
    if t == "arxiv":
        return 1
    return 2


def planner_node(state: ResearchState) -> dict:
    llm = get_json_llm()
    msg = llm.invoke(PLANNER_PROMPT.format(topic=state["topic"]))
    plan = _parse_json_list(msg.content, "sub_questions")
    if not plan:
        plan = [state["topic"]]
    return {"plan": plan[:5], "iteration": 0, "sources": [], "summaries": [], "gaps": plan}


def query_node(state: ResearchState) -> dict:
    llm = get_json_llm()
    msg = llm.invoke(QUERY_PROMPT.format(sub_questions=json.dumps(state["plan"])))
    queries = _parse_json_list(msg.content, "queries")
    if not queries:
        queries = state["plan"]
    return {"queries": queries[:4]}


def search_node(state: ResearchState) -> dict:
    from app.memory.vector_store import search_memory

    queries = state.get("queries") or [state["topic"]]
    queries = queries[:3]
    seen_urls = {s.get("url", "") for s in state["sources"]}
    found = []

    for q in queries:
        try:
            mem_results = search_memory(q, top_k=2)
            for h in mem_results:
                score = h.get("score", 0.0)
                if score < 0.45:
                    continue
                text = h.get("text", "") or ""
                if not text.strip():
                    continue
                text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()[:8]
                mem_url = f"memory://{h.get('source_id', 'unknown')}#{text_hash}"
                if mem_url in seen_urls:
                    continue
                seen_urls.add(mem_url)
                found.append({
                    "title": f"[سند محلی] {h.get('filename', 'unnamed')}",
                    "url": mem_url,
                    "snippet": text[:500],
                    "text": text,
                    "source": "memory",
                    "memory_score": score,
                })
        except Exception:
            pass

        try:
            results = search_arxiv.invoke({"query": q, "max_results": 3})
            for s in results:
                if s.get("url") and s["url"] not in seen_urls:
                    seen_urls.add(s["url"])
                    found.append(s)
        except Exception:
            pass

        try:
            results = search_web.invoke({"query": q, "max_results": 3})
            for s in results:
                if "error" in s:
                    continue
                if s.get("url") and s["url"] not in seen_urls:
                    seen_urls.add(s["url"])
                    found.append(s)
        except Exception:
            pass

    return {"sources": found[:15]}


def summarize_node(state: ResearchState) -> dict:
    already = {s.get("url", "") for s in state["summaries"]}
    new_sources = [s for s in state["sources"] if s.get("url", "") not in already]
    new_sources = sorted(new_sources, key=_source_priority)[:6]

    summaries = []
    llm = get_json_llm()

    arxiv_auto_downloaded = 0
    max_arxiv_downloads = settings.max_arxiv_downloads_per_research

    for s in new_sources:
        source_type = s.get("source", "")
        content = ""

        if source_type == "memory":
            content = s.get("text", "")
        elif source_type == "arxiv":
            content = s.get("abstract", "")
        else:
            url = s.get("url", "")
            snippet = s.get("snippet", "")
            if url and url.startswith("http"):
                try:
                    fetched = fetch_url.invoke({"url": url})
                    content = fetched.get("content", "") or snippet
                except Exception:
                    content = snippet
            else:
                content = snippet

        if not content.strip():
            continue

        prompt = SUMMARIZER_PROMPT.format(
            topic=state["topic"],
            title=s.get("title", ""),
            url=s.get("url", ""),
            content=content[:6000],
        )

        summary_text = ""
        try:
            msg = llm.invoke(prompt)
            data = _parse_json_dict(msg.content)
            summary_text = (data.get("summary") or "").strip()
        except Exception:
            summary_text = ""

        if not summary_text:
            fallback = content.strip().replace("\n", " ")[:220]
            if len(fallback) > 40:
                summary_text = fallback + "..."

        if not summary_text:
            continue

        summaries.append({
            "url": s.get("url", ""),
            "title": s.get("title", ""),
            "summary": summary_text,
            "source": source_type,
        })

        # Auto-download arxiv PDF
        if (
            source_type == "arxiv"
            and settings.auto_download_arxiv
            and arxiv_auto_downloaded < max_arxiv_downloads
        ):
            pdf_url = s.get("pdf_url", "")
            if pdf_url:
                try:
                    from app.documents.arxiv_download import download_and_index_arxiv
                    result = download_and_index_arxiv(pdf_url, s.get("title", ""))
                    status = result.get("status")
                    if status == "indexed":
                        arxiv_auto_downloaded += 1
                        print(f"[auto_arxiv] Indexed {result.get('arxiv_id','?')} ({result.get('chunks',0)} chunks, {result.get('chars',0)} chars)")
                    elif status == "skipped":
                        print(f"[auto_arxiv] Skipped {result.get('arxiv_id','?')} (already indexed)")
                    else:
                        print(f"[auto_arxiv] Failed {result.get('arxiv_id','?')}: {result.get('error','?')}")
                except Exception as e:
                    print(f"[auto_arxiv] Error: {e}")

    if arxiv_auto_downloaded > 0:
        print(f"[auto_arxiv] Total indexed this round: {arxiv_auto_downloaded}")

    return {"summaries": summaries}


def reflect_node(state: ResearchState) -> dict:
    llm = get_json_llm()
    summaries_json = json.dumps(state["summaries"], ensure_ascii=False)[:10000]
    msg = llm.invoke(REFLECT_PROMPT.format(
        topic=state["topic"],
        summaries=summaries_json,
    ))
    gaps = _parse_json_list(msg.content, "gaps")
    iteration = state["iteration"] + 1
    done = (not gaps) or (iteration >= state["max_iterations"])
    return {
        "gaps": gaps,
        "iteration": iteration,
        "done": done,
        "queries": gaps if not done else [],
    }


def should_continue(state: ResearchState) -> str:
    return "write" if state.get("done") else "search"


def writer_node(state: ResearchState) -> dict:
    summaries = state["summaries"]

    if summaries:
        evidence = "\n\n".join(
            f"[{i+1}] {s.get('title','')} ({s.get('url','')})\n{s.get('summary','')}"
            for i, s in enumerate(summaries)
        )
    else:
        evidence = "\n\n".join(
            f"[{i+1}] {s.get('title','')} ({s.get('url','')})\n"
            f"{s.get('abstract','') or s.get('snippet','')}"
            for i, s in enumerate(state["sources"][:8])
        )

    if not evidence.strip():
        return {"report": "# No evidence found\n\nCould not find relevant sources for this topic."}

    llm = get_llm()
    msg = llm.invoke(WRITER_PROMPT.format(
        topic=state["topic"],
        sub_questions=json.dumps(state["plan"]),
        evidence=evidence[:12000],
    ))
    return {"report": msg.content}


def critic_node(state: ResearchState) -> dict:
    llm = get_json_llm()
    evidence = json.dumps(state["summaries"], ensure_ascii=False)[:10000]
    msg = llm.invoke(CRITIC_PROMPT.format(
        report=state["report"][:10000],
        evidence=evidence,
    ))
    issues = _parse_json_list(msg.content, "issues")
    return {"critique": json.dumps(issues, ensure_ascii=False)}
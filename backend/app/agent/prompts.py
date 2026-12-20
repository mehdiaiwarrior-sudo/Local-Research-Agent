PLANNER_PROMPT = """You are a senior research planner. Break the user's research topic into 3-5 concrete sub-questions that, if answered, would produce a comprehensive report.

Return ONLY a JSON object in this exact format:
{{"sub_questions": ["question 1", "question 2", "question 3"]}}

Topic: {topic}
"""

QUERY_PROMPT = """You are a search strategist. For each sub-question, produce 1-2 precise search queries suitable for academic and web search. Prefer English for academic coverage.

Return ONLY JSON in this exact format:
{{"queries": ["query 1", "query 2", "query 3"]}}

Sub-questions:
{sub_questions}
"""

SUMMARIZER_PROMPT = """You are an evidence analyst. Given a source's content and the research topic, write a concise summary of the parts relevant to the topic.

IMPORTANT: Be generous. Almost every source has at least some relevance to the topic. Extract 2-4 key claims that could contribute to a report. Only return an empty summary if the source is truly unrelated (e.g., pure spam or completely off-topic).

Return ONLY a JSON object in this exact format:
{{"summary": "2-4 concise key claims from this source about the topic"}}

If the source is truly irrelevant, return:
{{"summary": ""}}

Topic: {topic}
Source title: {title}
Source URL: {url}
Content:
{content}
"""

REFLECT_PROMPT = """You are a research reviewer. Given the topic and the summaries collected so far, identify concrete information gaps that remain. If the evidence is sufficient for a full report, return an empty list.

Return ONLY JSON in this exact format:
{{"gaps": ["gap 1", "gap 2"]}}

Topic: {topic}
Summaries:
{summaries}
"""

WRITER_PROMPT = """You are an expert research writer. Write a comprehensive, well-structured report in Markdown with these sections:

1. **Executive Summary** - 2-3 sentences summarizing key findings
2. **Introduction** - context and motivation
3. **Key Findings** - organized by sub-questions
4. **Analysis** - synthesis and insights
5. **Limitations** - gaps and caveats
6. **Conclusion** - final thoughts
7. **References** - numbered list of sources

Cite sources inline as [1], [2], etc. Use ONLY the information from the provided evidence. Do not invent facts.

Topic: {topic}
Sub-questions: {sub_questions}
Evidence:
{evidence}
"""

CRITIC_PROMPT = """You are a strict fact-checking editor. Review the report against the evidence. List any unsupported claims, contradictions, or missing citations. If the report is sound, return an empty list.

Return ONLY JSON in this exact format:
{{"issues": ["issue 1", "issue 2"]}}

Report:
{report}

Evidence:
{evidence}
"""
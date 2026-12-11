import os
import asyncio
from urllib import response
from ddgs import DDGS

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from typing import TypedDict


from ddgs.exceptions import DDGSException, TimeoutException
from urllib.parse import urlparse, urljoin

import httpx
from bs4 import BeautifulSoup

load_dotenv(override=True)


# 1. Define the shared state
class ResearchState(TypedDict):
    company: str
    period: str
    focus: str
    research_plan: list[str]
    search_results: list[dict]
    source_contents: list[dict]
    report: str


# 2. Initialize the Groq model

# Shared model configuration
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# LLM for research planning
planner_llm = ChatGroq(
    model=MODEL,
    api_key=GROQ_API_KEY,
    temperature=0,
    max_tokens=1200,
)

# LLM for final report generation
research_llm = ChatGroq(
    model=MODEL,
    api_key=GROQ_API_KEY,
    temperature=0,
    max_tokens=4000,
)



# 3. Define the research node

async def research_node(state: ResearchState):

    plan = "\n".join(state["research_plan"])

    retrieved_sources = [
        source
        for source in state["source_contents"]
        if source.get("status") == "retrieved"
        and source.get("content")
    ]

    # Limit the number of sources
    MAX_SOURCES = 6

    # Limit total evidence size, not just individual source size
    TOTAL_CHAR_BUDGET = 12000

    source_parts = []
    remaining_chars = TOTAL_CHAR_BUDGET

    for i, source in enumerate(
        retrieved_sources[:MAX_SOURCES],
        start=1
    ):

        if remaining_chars <= 0:
            break

        content = source.get("content", "")

        content = content[:min(2000, remaining_chars)]

        if not content.strip():
            continue

        source_block = f"""
[S{i}]
Title: {source.get('title', '')}
URL: {source.get('url', '')}
Related question: {source.get('question', '')}

Content:
{content}
"""

        source_parts.append(source_block)

        remaining_chars -= len(content)

    source_text = "\n".join(source_parts)

    if not source_parts:
        source_text = (
            "No source pages were successfully retrieved. "
            "Do not generate factual financial conclusions."
        )

    prompt = f"""
You are a professional financial research analyst.

Company: {state['company']}
Research period: {state['period']}
Focus: {state['focus']}

Research questions:
{plan}

Retrieved source material:
{source_text}

TASK:
Prepare a complete, detailed and well-structured financial
research report using the available evidence.

REPORT STRUCTURE:

1. Executive Summary
   - Summarize the company's current position.
   - Highlight the most important findings.

2. Business Overview
   - Explain the company's major business segments.
   - Discuss relevant revenue drivers.

3. Financial Performance
   - Discuss reported revenue, profitability and other
     available financial metrics.
   - Explain significant changes and trends.

4. Major Business Developments
   - Discuss relevant product launches, partnerships,
     acquisitions and strategic developments.

5. Competitive Landscape
   - Discuss relevant competitors and competitive positioning.

6. Risks and Challenges
   - Identify material business, financial and regulatory risks.

7. Outlook
   - Discuss management guidance and potential developments.
   - Clearly distinguish reported guidance from your analysis.

8. Conclusion
   - Summarize the most important findings and uncertainties.

9. Sources
   - List source titles and their corresponding URLs.

REPORTING REQUIREMENTS:

1. Address all relevant research questions.
2. Use only facts supported by retrieved source content.
3. Never invent financial figures, dates or events.
4. Cite factual claims using [S1], [S2], etc.
5. Distinguish reported facts from analytical interpretations.
6. Identify missing, conflicting or insufficient evidence.
7. Strictly respect the requested research period.
8. Do not mix historical performance with future projections.
9. Avoid repeating the same information across sections.
10. Do not treat search snippets as verified evidence.

COMPLETENESS REQUIREMENTS:

- Produce a complete report rather than an introductory summary.
- Aim for approximately 1,200–1,300 words when sufficient
  evidence is available.
- Cover every relevant report section with meaningful analysis.
- Prioritize important financial findings over generic descriptions.
- Do not unnecessarily shorten sections.
- Complete the conclusion and Sources section.
- Never fabricate information to fill gaps.
- If evidence is insufficient, explicitly explain the limitation.

Return the report in clean Markdown.
"""

    response = await research_llm.ainvoke(prompt)

    print("Research token usage:", response.usage_metadata)
    print("Research response metadata:", response.response_metadata.get("finish_reason"))

    return {
        "report": response.content
    }



#4. Add the planner node
async def planner_node(state: ResearchState):
    prompt = f"""
    You are a financial research planner.

    Create a research plan for the following company.

    Company: {state['company']}
    Period: {state['period']}
    Focus: {state['focus']}

    Generate 5 to 7 specific research questions.

    Cover the following areas where relevant:
    - Business overview
    - Financial performance
    - Latest earnings and guidance
    - Major developments
    - Competitors
    - Risks and potential catalysts

    Return only the research questions as a numbered list.
    """

    response = await planner_llm.ainvoke(prompt)

    questions = [
        line.strip()
        for line in response.content.splitlines()
        if line.strip()
    ]

    return {
        "research_plan": questions
    }

#5. Add web search node
async def web_search_node(state: ResearchState):

    company = state["company"]
    period = state["period"]
    questions = state["research_plan"]

    all_results = []

    def perform_search(query: str):
        try:
            with DDGS() as ddgs:
                return list(
                    ddgs.text(
                        query,
                        max_results=3,
                    )
                )

        except (DDGSException, TimeoutException) as exc:
            print(f"DuckDuckGo search failed for: {query}")
            print(f"Error: {type(exc).__name__}: {exc}")
            return []

    
    for question in questions:

        query = f"{company} {period} {question}"

        results = await asyncio.to_thread(
            perform_search,
            query,
        )

        for result in results:
            url = result.get("href", "")

            # Convert relative URLs into absolute URLs
            url = urljoin("https://duckduckgo.com", url)

            parsed_url = urlparse(url)

            if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
                print(f"Skipping invalid URL: {url}")
                continue

            all_results.append({
                "title": result.get("title", ""),
                "url": url,
                "snippet": result.get("body", ""),
                "question": question,
            })

    return {
        "search_results": all_results
    }

# 6. Add source content node
async def read_sources_node(state: ResearchState):
    source_contents = []

    async with httpx.AsyncClient(
        timeout=15,
        follow_redirects=True,
        headers={"User-Agent": "Mozilla/5.0"},
    ) as client:
        for result in state["search_results"]:
            try:
                response = await client.get(result["url"])
                response.raise_for_status()

                soup = BeautifulSoup(response.text, "html.parser")

                # Remove page elements that usually aren't article text
                for element in soup(["script", "style", "nav", "footer", "header"]):
                    element.decompose()

                text = soup.get_text(" ", strip=True)

                source_contents.append({
                    "title": result["title"],
                    "url": result["url"],
                    "question": result["question"],
                    "content": text[:8000],
                    "status": "retrieved",
                    "snippet": result.get("snippet", ""),
                })

            except Exception as exc:
                print(f"Could not read {result['url']}: {exc}")

                # Preserve the search result even when the page cannot be fetched
                source_contents.append({
                    "title": result["title"],
                    "url": result["url"],
                    "question": result["question"],
                    "content": "",
                    "status": "failed",
                    "error": str(exc),
                    "snippet": result.get("snippet", ""),
                })

    return {"source_contents": source_contents}

# 7. Build the graph
builder = StateGraph(ResearchState)

builder.add_node("planner", planner_node)
builder.add_node("web_search", web_search_node)
builder.add_node("research", research_node)
builder.add_node("read_sources", read_sources_node)

builder.add_edge(START, "planner")
builder.add_edge("planner", "web_search")
builder.add_edge("web_search", "read_sources")
builder.add_edge("read_sources", "research")
builder.add_edge("research", END)

research_graph = builder.compile()
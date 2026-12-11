# import json
# import os
# from pathlib import Path
# from typing import Any

# import httpx
# from agents import Agent, Runner, function_tool
# from dotenv import load_dotenv
# from fastapi import FastAPI, HTTPException
# from fastapi.responses import FileResponse
# from fastapi.staticfiles import StaticFiles
# from openai import APIError
# from pydantic import BaseModel, Field


import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from graph import research_graph

# This project intentionally treats its local .env as the source of truth. This
# avoids silently using a stale GROQ_API_KEY inherited from a parent process.
load_dotenv(override=True)

app = FastAPI(title="Financial Research Agent", version="0.1.0")
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")



class ResearchRequest(BaseModel):
    company: str = Field(min_length=1, max_length=200)
    period: str = Field(
        default="6 months",
        min_length=1,
        max_length=100,
    )
    focus: str = Field(
        default="Full company research",
        min_length=1,
        max_length=1000,
    )

    @field_validator("company", "period", "focus")
    @classmethod
    def validate_not_empty(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty or whitespace.")

        return value

# @function_tool
# async def search_web(query: str) -> str:
#     """Search the live web for company research."""
#     data = await olostep("/searches", {"query": query, "limit": 5})
#     return json.dumps(data.get("result", {}).get("links", []))


# @function_tool
# async def read_source(url: str) -> str:
#     """Read an important source found during research."""
#     data = await olostep(
#         "/scrapes",
#         {"url_to_scrape": url, "formats": ["markdown"], "remove_images": True},
#     )
#     return data.get("result", {}).get("markdown_content", "")[:15000]


# research_agent = Agent(
#     name="Financial Research Analyst",
#     model=MODEL,
#     instructions="""
# Research the public company provided by the user.

# Investigate its business, recent financial performance, latest earnings and
# guidance, major developments during the requested period, competitors, risks,
# and potential catalysts. Prioritize investor-relations pages, regulatory
# filings, earnings releases, and reputable financial publications. Verify
# important figures, separate facts from interpretation, and include source URLs.
# Return a concise, structured report. Do not provide personalized investment advice.
# """,
#     tools=[search_web, read_source],
# )


# async def run_research(request: ResearchRequest) -> str:
#     prompt = f"""
# Company: {request.company.strip()}
# Research period: {request.period.strip()}
# Focus: {request.focus.strip()}

# Research the company and produce a concise financial research report.
# """
#     result = await Runner.run(research_agent, prompt, max_turns=12)
#     return str(result.final_output)


# Research endpoint
@app.post("/research")
async def research(request: ResearchRequest):

    # Validate API configuration
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured.",
        )

    # Prepare initial LangGraph state
    initial_state = {
        "company": request.company.strip(),
        "period": request.period.strip(),
        "focus": request.focus.strip(),
        "research_plan": [],
        "search_results": [],
        "source_contents": [],
        "report": "",
    }

    try:
        # Execute existing LangGraph
        result = await research_graph.ainvoke(initial_state)

        report = result.get("report")

        if not report:
            raise RuntimeError(
                "Research graph completed without generating a report."
            )

        return {
            "company": request.company.strip(),
            "report": report,
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Research execution failed: {exc}",
        ) from exc


@app.get("/", response_class=FileResponse)
async def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")

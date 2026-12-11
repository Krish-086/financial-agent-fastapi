# Financial Research Agent

A financial research application built with **FastAPI, LangGraph, and Groq** that researches public companies over a specified period and generates structured reports using web search and source extraction. It includes a responsive web interface and a REST API.

## Live Demo

**Try the application:** https://financial-agent-fastapi.onrender.com

**API Documentation:** https://financial-agent-fastapi.onrender.com/docs

## Features

- Automated research planning using LangGraph and Groq.
- Live web search using DuckDuckGo.
- Webpage content extraction using HTTPX and BeautifulSoup.
- Research coverage of financial performance, earnings, business developments, competitors, risks, and potential catalysts.
- Structured financial research reports based on retrieved sources.
- Responsive HTML, CSS, and JavaScript interface.
- REST API with input validation and error handling.
- Swagger API documentation.


### Technology Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Agent orchestration | LangGraph |
| LLM integration | LangChain Groq |
| LLM | Groq-hosted `openai/gpt-oss-120b` |
| Web search | DuckDuckGo (`ddgs`) |
| Web scraping | HTTPX, BeautifulSoup |
| Frontend | HTML, CSS, JavaScript |
| Package management | uv |

## Setup

### Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Groq API key

### 1. Clone the repository

```cmd
git clone https://github.com/Krish-086/financial-agent-fastapi.git
cd fastapi-financial-agent
```

### 2. Install dependencies

```cmd
uv sync
```

### 3. Configure environment variables

Create your local environment file:

```cmd
copy .env.example .env
```

Configure `.env`:

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Never commit your `.env` file or expose your API key.

## Run Locally

Start the FastAPI application:

```cmd
uv run uvicorn main:app --reload
```

Access the application:

- **Web interface:** http://127.0.0.1:8000/
- **API documentation:** http://127.0.0.1:8000/docs
- **OpenAPI schema:** http://127.0.0.1:8000/openapi.json

## API

Send a `POST` request to `/research`.

### Request

```json
{
  "company": "NVIDIA",
  "period": "6 months",
  "focus": "Full company research"
}
```

### Response

```json
{
  "company": "NVIDIA",
  "report": "...structured financial research report..."
}
```

The research workflow generates research questions, retrieves relevant web results, extracts webpage content, and uses the collected information to generate a report.

Research duration depends on the number of searches, source availability, webpage response times, and LLM processing.

## Project Structure

```text
fastapi-financial-agent/
├── main.py              # FastAPI application and API endpoints
├── graph.py             # LangGraph research workflow
├── static/
│   ├── index.html       # Web interface
│   ├── styles.css       # Frontend styling
│   ├── app.js           # Frontend interactions and API calls
│   └── image.png        # Architecture diagram
├── tests/
│   └── test_app.py      # Automated API tests
├── .env.example         # Environment configuration template
├── .gitignore
├── pyproject.toml       # Dependencies and project configuration
├── uv.lock              # Locked dependency versions
└── README.md
```

## Tests

Run the automated test suite:

```cmd
uv run pytest -v
```

Check Python syntax:

```cmd
uv run python -m compileall -q main.py graph.py tests
```

The automated tests cover:

- Homepage and static asset delivery.
- Missing Groq API key handling.
- Request validation.
- Successful FastAPI-to-LangGraph integration using a mocked graph.
- Graph exception handling.

External LLM calls and web searches are mocked during these tests.

## Error Handling

| HTTP Status | Meaning |
|---|---|
| `422` | Invalid request input |
| `502` | Research graph execution failed |
| `503` | Groq API key is missing |

## Deployment

The application is deployed on **Render** and is publicly accessible.

- **Live Application:** https://financial-agent-fastapi.onrender.com
- **API Documentation:** https://financial-agent-fastapi.onrender.com/docs

The application uses Render's free web service tier. Free instances spin down after periods of inactivity, so the first request after inactivity may take some time to complete.

Environment variables (`GROQ_API_KEY` and `GROQ_MODEL`) are configured securely through Render's dashboard and are not stored in the repository.

## Disclaimer

This project provides informational research based on publicly available sources. It does not provide personalized financial or investment advice.
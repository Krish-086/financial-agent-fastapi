# Financial Research AI Agent

A FastAPI application that uses the OpenAI Agents SDK, GPT-5.6 Luna, and
Olostep to produce sourced public-company research. It includes a responsive
browser interface and a reusable REST API.

## Features

- Live web search and source reading through Olostep
- Autonomous research with the OpenAI Agents SDK
- Coverage of financial performance, earnings, developments, competitors, risks, and potential catalysts
- Responsive HTML, CSS, and JavaScript interface
- Swagger API documentation, input validation, and provider-error handling

## Architecture

![Financial Research AI Agent Architecture](/static/image.png)

## Setup

Requirements:

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- OpenAI and Olostep API keys

Install dependencies and create the environment file:

```powershell
uv sync
Copy-Item .env.example .env
```

Configure `.env`:

```dotenv
OPENAI_API_KEY=your_openai_key
OLOSTEP_API_KEY=your_olostep_key
OPENAI_MODEL=gpt-5.6-luna
```

The application uses `load_dotenv(override=True)`, so values in this project's
`.env` take precedence over inherited environment variables. This prevents an
API key from another OpenAI project being used accidentally. Never commit
`.env`.

## Run locally

```powershell
uv run fastapi dev main.py
```

- App: `http://127.0.0.1:8000/`
- API docs: `http://127.0.0.1:8000/docs`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`

## API

Send a `POST` request to `/research`:

```json
{
  "company": "NVIDIA",
  "period": "6 months",
  "focus": "Full company research"
}
```

Example response:

```json
{
  "company": "NVIDIA",
  "report": "...sourced financial research report..."
}
```

Research can take several seconds because the agent may perform multiple live
searches and source reads. Provider usage may incur charges.

## Project structure

```text
main.py              FastAPI app, research agent, and Olostep tools
static/index.html     Browser interface
static/styles.css     Responsive design
static/app.js         API and interface interactions
tests/test_app.py     Automated tests
.env.example          Configuration template
pyproject.toml        Dependencies and test settings
```

## Tests

```powershell
uv run pytest
uv run python -m compileall -q main.py tests
```

Verified locally:

- 7 automated tests passed
- GPT-5.6 Luna Responses API and Agents SDK calls passed
- The browser app, static assets, docs, and live `/research` endpoint passed
  HTTP smoke testing

Automated tests mock paid provider calls; live tests require valid API keys.

## Errors

| Status | Meaning |
| --- | --- |
| `422` | Invalid request input |
| `502` | OpenAI or Olostep request failed |
| `503` | Required API keys are missing |

If GPT-5.6 Luna returns `model_not_found`, verify that the key in `.env` belongs
to an OpenAI project with access to `gpt-5.6-luna`.

## Deployment

The application has not been deployed. When deploying, store both API keys as
hosting-platform secrets rather than including `.env` in the deployment.

## Disclaimer

This project provides informational research from public sources, not
personalized financial or investment advice.


# Financial Research Agent

A financial research application built with **FastAPI, LangGraph, and Groq** that researches public companies over a specified period and generates structured reports using web search and source extraction. It includes a responsive web interface and a REST API.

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

The application has not yet been deployed.

For deployment, configure `GROQ_API_KEY` and `GROQ_MODEL` through your hosting platform's environment-variable settings rather than committing a `.env` file.

## Disclaimer

This project provides informational research based on publicly available sources. It does not provide personalized financial or investment advice.
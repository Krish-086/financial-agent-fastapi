# import json

# import httpx
# import pytest
# from fastapi.testclient import TestClient

# import main


# client = TestClient(main.app)


# def test_home_page() -> None:
#     response = client.get("/")
#     assert response.status_code == 200
#     assert "Financial Research Agent" in response.text
#     assert 'id="research-form"' in response.text
#     assert 'href="/static/styles.css"' in response.text
#     assert 'src="/static/app.js"' in response.text
#     assert "marked.min.js" in response.text
#     assert "purify.min.js" in response.text


# def test_static_assets() -> None:
#     css = client.get("/static/styles.css")
#     javascript = client.get("/static/app.js")
#     assert css.status_code == 200
#     assert javascript.status_code == 200
#     assert "--green" in css.text
#     assert 'fetch("/research"' in javascript.text
#     assert "DOMPurify.sanitize" in javascript.text
#     assert "marked.parse" in javascript.text


# def test_research_requires_keys(monkeypatch: pytest.MonkeyPatch) -> None:
#     monkeypatch.delenv("OPENAI_API_KEY", raising=False)
#     monkeypatch.delenv("OLOSTEP_API_KEY", raising=False)
#     response = client.post("/research", json={"company": "NVIDIA"})
#     assert response.status_code == 503


# def test_research_validates_empty_company() -> None:
#     response = client.post("/research", json={"company": ""})
#     assert response.status_code == 422


# def test_research_returns_agent_report(monkeypatch: pytest.MonkeyPatch) -> None:
#     monkeypatch.setenv("OPENAI_API_KEY", "test")
#     monkeypatch.setenv("OLOSTEP_API_KEY", "test")

#     async def fake_run(request: main.ResearchRequest) -> str:
#         assert request.period == "6 months"
#         return "# NVIDIA report\nSources: https://example.com"

#     monkeypatch.setattr(main, "run_research", fake_run)
#     response = client.post("/research", json={"company": " NVIDIA "})
#     assert response.status_code == 200
#     assert response.json() == {
#         "company": "NVIDIA",
#         "report": "# NVIDIA report\nSources: https://example.com",
#     }


# def test_research_converts_provider_error_to_bad_gateway(
#     monkeypatch: pytest.MonkeyPatch,
# ) -> None:
#     monkeypatch.setenv("OPENAI_API_KEY", "test")
#     monkeypatch.setenv("OLOSTEP_API_KEY", "test")

#     async def failed_run(request: main.ResearchRequest) -> str:
#         raise httpx.ConnectError("provider unavailable")

#     monkeypatch.setattr(main, "run_research", failed_run)
#     response = client.post("/research", json={"company": "NVIDIA"})
#     assert response.status_code == 502
#     assert "provider unavailable" in response.json()["detail"]


# @pytest.mark.asyncio
# async def test_olostep_sends_authorization(monkeypatch: pytest.MonkeyPatch) -> None:
#     monkeypatch.setenv("OLOSTEP_API_KEY", "secret")

#     def handler(request: httpx.Request) -> httpx.Response:
#         assert request.headers["Authorization"] == "Bearer secret"
#         assert json.loads(request.content) == {"query": "NVIDIA"}
#         return httpx.Response(200, json={"result": {"links": []}})

#     transport = httpx.MockTransport(handler)
#     original_client = httpx.AsyncClient
#     monkeypatch.setattr(
#         main.httpx,
#         "AsyncClient",
#         lambda **kwargs: original_client(transport=transport, **kwargs),
#     )
#     data = await main.olostep("/searches", {"query": "NVIDIA"})
#     assert data == {"result": {"links": []}}



import pytest
from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


def test_home_page() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Financial Research Agent" in response.text
    assert 'id="research-form"' in response.text
    assert 'href="/static/styles.css"' in response.text
    assert 'src="/static/app.js"' in response.text
    assert "marked.min.js" in response.text
    assert "purify.min.js" in response.text


def test_static_assets() -> None:
    css = client.get("/static/styles.css")
    javascript = client.get("/static/app.js")

    assert css.status_code == 200
    assert javascript.status_code == 200
    assert "--green" in css.text
    assert 'fetch("/research"' in javascript.text
    assert "DOMPurify.sanitize" in javascript.text
    assert "marked.parse" in javascript.text


def test_research_requires_groq_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    response = client.post(
        "/research",
        json={"company": "NVIDIA"}
    )

    assert response.status_code == 503


def test_research_validates_empty_company():
    response = client.post(
        "/research",
        json={"company": ""}
    )

    assert response.status_code == 422


def test_research_returns_agent_report(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")

    async def fake_ainvoke(state):
        assert state["company"] == "NVIDIA"
        assert state["period"] == "6 months"
        return {
            "report": "# NVIDIA report\nSources: https://example.com"
        }

    monkeypatch.setattr(
        main.research_graph,
        "ainvoke",
        fake_ainvoke
    )

    response = client.post(
        "/research",
        json={"company": " NVIDIA "}
    )

    assert response.status_code == 200
    assert response.json() == {
        "company": "NVIDIA",
        "report": "# NVIDIA report\nSources: https://example.com"
    }


def test_research_converts_graph_error_to_bad_gateway(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")

    async def failed_ainvoke(state):
        raise RuntimeError("Research graph failed")

    monkeypatch.setattr(
        main.research_graph,
        "ainvoke",
        failed_ainvoke
    )

    response = client.post(
        "/research",
        json={"company": "NVIDIA"}
    )

    assert response.status_code == 502
    assert "Research graph failed" in response.json()["detail"]

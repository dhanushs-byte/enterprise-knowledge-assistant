import pytest
from fastapi.testclient import TestClient
from knowledge_assistant.api import app, assistant
from knowledge_assistant.generation import FALLBACK

client = TestClient(app)

class FakeRetriever:
    chunks = [{"chunk_id":"c1","file":"leave_policy.pdf","page":4,
               "snippet":"Employees receive 12 casual leaves.","text":"Employees receive 12 casual leaves."}]
    def search(self, query):
        return self.chunks

def fake_generator(question, chunks):
    return "Employees receive 12 casual leaves. [leave_policy.pdf, p.4]"

@pytest.fixture(autouse=True)
def patch_assistant(monkeypatch):
    assistant.retriever = FakeRetriever()
    assistant.generator = fake_generator

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_ask_requires_api_key():
    response = client.post("/ask", json={"question":"How many casual leaves?"})
    assert response.status_code == 401

def test_ask_returns_answer_sources_confidence():
    response = client.post("/ask", headers={"X-API-Key":"test-secret"},
                           json={"question":"How many casual leaves?"})
    assert response.status_code == 200
    body = response.json()
    assert "[leave_policy.pdf, p.4]" in body["answer"]
    assert body["sources"][0]["file"] == "leave_policy.pdf"
    assert "confidence" in body

def test_ask_rejects_invalid_key():
    response = client.post("/ask", headers={"X-API-Key":"wrong"},
                           json={"question":"How many casual leaves?"})
    assert response.status_code == 401

def test_ask_validates_question_length():
    response = client.post("/ask", headers={"X-API-Key":"test-secret"},
                           json={"question":"x"})
    assert response.status_code == 422

def test_ask_handles_generator_failure(monkeypatch):
    def broken(question, chunks):
        raise RuntimeError("simulated model failure")
    assistant.generator = broken
    response = client.post("/ask", headers={"X-API-Key":"test-secret"},
                           json={"question":"How many casual leaves?"})
    assert response.status_code == 502

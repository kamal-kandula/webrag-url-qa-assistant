from fastapi.testclient import TestClient
from webrag_url_qa_assistant.api import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_retrieval_parameters_reach_core():
    response = client.post("/analyze", json={"records":[
        {"source_id":"policy","url":"https://example.org/policy","text":"Remote work requires manager approval."},
        {"source_id":"travel","url":"https://example.org/travel","text":"Travel expenses require receipts."}],
        "question":"remote work approval","top_k":1})
    assert response.status_code == 200
    assert response.json()["result"][0]["source_id"] == "policy"

def test_invalid_url_is_rejected():
    response = client.post("/analyze", json={"records":[
        {"url":"file:///etc/passwd","text":"not safe"}],"question":"safe"})
    assert response.status_code == 422

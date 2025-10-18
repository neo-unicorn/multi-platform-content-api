from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_post():
    response = client.post("/posts/", headers={"X-Token": "fake-super-secret-token"}, json={})
    assert response.status_code == 200
    assert response.json() == {"message": "Post created and scheduled."}

def test_get_post_status():
    response = client.get("/posts/123", headers={"X-Token": "fake-super-secret-token"})
    assert response.status_code == 200
    assert response.json() == {"post_id": 123, "status": "pending"}

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_login_redirect():
    response = client.get("/auth/login/twitter", headers={"X-Token": "fake-super-secret-token"})
    assert response.status_code == 200
    assert response.json() == {"message": "Redirecting to twitter for authentication."}

def test_callback():
    response = client.get("/auth/callback/twitter?code=testcode", headers={"X-Token": "fake-super-secret-token"})
    assert response.status_code == 200
    assert response.json() == {"message": "Handling callback from twitter with code: testcode"}

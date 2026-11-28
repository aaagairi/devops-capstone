import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
from app import app

def test_health():
    c = app.test_client()
    r = c.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"

def test_api_requires_login():
    c = app.test_client()
    assert c.get("/api/tasks").status_code == 401

def test_register_login_and_create_task():
    c = app.test_client()
    c.post("/register", data={"username": "adi", "password": "pw"})
    c.post("/login", data={"username": "adi", "password": "pw"})
    r = c.post("/api/tasks", json={"title": "learn devops"})
    assert r.status_code == 201
    assert len(c.get("/api/tasks").get_json()) == 1

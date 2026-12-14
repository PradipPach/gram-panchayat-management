import os
os.environ["DATABASE_URL"] = "sqlite:///./test_gp.db"
if os.path.exists("test_gp.db"):
    os.remove("test_gp.db")

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="module")
def c():
    with TestClient(app) as client:
        yield client


def token(c, user, pw):
    r = c.post("/api/auth/login", json={"username": user, "password": pw})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def test_login_and_no_token(c):
    assert c.post("/api/auth/login", json={"username": "sarpanch", "password": "bad"}).status_code == 401
    assert c.get("/api/modules/2").status_code == 401
    assert c.post("/api/auth/login", json={"username": "gramsevak", "password": "gramsevak@123"}).json()["modules"] == list(range(1, 21))


def test_login_rate_limit():
    with TestClient(app, client=("198.51.100.23", 50000)) as limited:
        for _ in range(10):
            assert limited.post(
                "/api/auth/login", json={"username": "sarpanch", "password": "bad"}
            ).status_code == 401
        response = limited.post(
            "/api/auth/login", json={"username": "sarpanch", "password": "bad"}
        )
        assert response.status_code == 429
        assert int(response.headers["Retry-After"]) > 0


def test_role_access(c):
    water = token(c, "water", "water@123")
    assert c.get("/api/modules/2", headers=water).status_code == 403      # not allowed
    assert c.get("/api/modules/8", headers=water).status_code == 200      # allowed
    sar = token(c, "sarpanch", "sarpanch@123")
    assert c.get("/api/modules/14", headers=sar).status_code == 200
    assert c.post("/api/modules/14", json={"item": "x"}, headers=sar).status_code == 403  # view only


def test_add_record_and_number_check(c):
    op = token(c, "operator", "operator@123")
    r = c.post("/api/modules/2", json={"name": "Test Person", "mobile": "99", "ward": "3"}, headers=op)
    assert r.status_code == 200
    rows = c.get("/api/modules/2", headers=op).json()["rows"]
    assert rows[0]["name"] == "Test Person" and rows[0]["code"].startswith("C-")
    assert c.post("/api/modules/6", json={"owner": "A", "house_no": "1", "area_sqft": "abc"}, headers=op).status_code == 422


def test_citizen_sees_only_own(c):
    cit = token(c, "citizen", "citizen@123")
    own = c.get("/api/modules/5", headers=cit).json()["rows"]
    assert [r["code"] for r in own] == ["CT-044"]
    c.post("/api/modules/11", json={"citizen": "someone else", "issue": "Drain blocked", "ward": "1"}, headers=cit)
    rows = c.get("/api/modules/11", headers=cit).json()["rows"]
    assert len(rows) == 1 and rows[0]["citizen"] == "Ramesh Patil"


def test_payment_updates_tax_and_receipt(c):
    op = token(c, "operator", "operator@123")
    r = c.post("/api/modules/16", json={"payer": "Shivaji Stores", "paid_for": "P203", "amount": "500"}, headers=op)
    assert r.status_code == 200
    tax = {x["code"]: x for x in c.get("/api/modules/7", headers=op).json()["rows"]}
    assert tax["P203"]["pending"] == 1380 and tax["P203"]["status"] == "Partial"
    pdf = c.get(f"/api/payments/{r.json()['code']}/receipt", headers=op)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    due = c.get("/api/tax/P203/due", headers=op).json()
    assert due["pending"] == 1380 and due["total_due"] >= 1380


def test_generate_demands_dashboard_reports(c):
    gs = token(c, "gramsevak", "gramsevak@123")
    op = token(c, "operator", "operator@123")
    c.post("/api/modules/6", json={"owner": "New Owner", "house_no": "9", "area_sqft": "500"}, headers=op)
    r = c.post("/api/tax/generate-demands", headers=op).json()
    assert r["created"] == 1
    assert c.post("/api/tax/generate-demands", headers=op).json()["created"] == 0   # no duplicates
    d = c.get("/api/dashboard", headers=gs).json()
    assert d["citizens"] >= 4 and d["properties"] == 4
    assert len(c.get("/api/reports/defaulters", headers=gs).json()) >= 3
    assert c.get("/api/reports/income-expense", headers=gs).json()["balance"] == 474500

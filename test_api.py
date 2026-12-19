from app import app

c = app.test_client()


def test_health():
    assert c.get("/health").json == {"status": "ok"}


def test_leave_balance_ok():
    r = c.get("/leave/balance?employee_id=e101")
    assert r.status_code == 200 and r.json["total_days"] == 26


def test_leave_balance_errors():
    assert c.get("/leave/balance").status_code == 400
    assert c.get("/leave/balance?employee_id=X999").status_code == 404


def test_ticket_flow():
    r = c.post("/tickets", json={"employee_id": "E102", "category": "IT",
                                 "description": "Laptop will not boot"})
    assert r.status_code == 201
    tid = r.json["ticket_id"]
    assert c.get(f"/tickets/{tid}").json["status"] == "Open"


def test_ticket_validation():
    assert c.post("/tickets", json={"employee_id": "E102", "category": "food",
                                    "description": "Laptop will not boot"}).status_code == 400
    assert c.post("/tickets", json={"employee_id": "E102", "category": "it",
                                    "description": "hi"}).status_code == 400
    assert c.get("/tickets/TKT-0").status_code == 404


def test_password_reset():
    assert c.post("/password-reset", json={"employee_id": "E103"}).status_code == 200
    assert c.post("/password-reset", json={"employee_id": "nope"}).status_code == 404

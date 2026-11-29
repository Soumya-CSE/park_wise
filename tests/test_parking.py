import os
import sys
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from billing import calculate_fee  # noqa: E402
from config import Config  # noqa: E402

RATES = Config.RATES
T0 = datetime(2026, 1, 1, 10, 0, 0)


# ---------------------------------------------------------------- billing
def test_grace_period_is_free():
    assert calculate_fee("car", T0, T0 + timedelta(minutes=5), RATES) == 0


def test_first_hour_flat():
    assert calculate_fee("car", T0, T0 + timedelta(minutes=45), RATES) == 30
    assert calculate_fee("car", T0, T0 + timedelta(minutes=60), RATES) == 30


def test_additional_hours_round_up():
    # 61 min -> 2 started hours -> 30 + 20
    assert calculate_fee("car", T0, T0 + timedelta(minutes=61), RATES) == 50
    assert calculate_fee("bike", T0, T0 + timedelta(hours=3), RATES) == 20


def test_daily_cap_and_multi_day():
    assert calculate_fee("car", T0, T0 + timedelta(hours=20), RATES) == 200
    assert calculate_fee("car", T0, T0 + timedelta(hours=25), RATES) == 200 + 30


def test_lost_ticket_penalty():
    fee = calculate_fee("car", T0, T0 + timedelta(minutes=5), RATES, lost_ticket=True, lost_penalty=100)
    assert fee == 130


def test_invalid_inputs():
    with pytest.raises(ValueError):
        calculate_fee("plane", T0, T0, RATES)
    with pytest.raises(ValueError):
        calculate_fee("car", T0, T0 - timedelta(minutes=1), RATES)


# ---------------------------------------------------------------- app fixtures
@pytest.fixture()
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db"), "SECRET_KEY": "x"})
    return app.test_client()


def login(client, user="admin", pw="Admin@12345"):
    return client.post("/login", data={"username": user, "password": pw}, follow_redirects=True)


# ---------------------------------------------------------------- auth
def test_login_required_redirect(client):
    r = client.get("/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_api_requires_auth(client):
    assert client.get("/api/status").status_code == 401


def test_login_and_dashboard(client):
    r = login(client)
    assert b"Dashboard" in r.data


def test_bad_password_and_lockout(client):
    for _ in range(5):
        client.post("/login", data={"username": "admin", "password": "wrong"})
    r = client.post("/login", data={"username": "admin", "password": "Admin@12345"}, follow_redirects=True)
    assert b"locked" in r.data.lower()


def test_attendant_cannot_access_admin(client):
    login(client, "attendant", "Attend@12345")
    assert client.get("/admin/slots").status_code == 403
    assert client.get("/admin/audit").status_code == 403


def test_open_redirect_blocked(client):
    r = client.post("/login?next=//evil.com", data={"username": "admin", "password": "Admin@12345"})
    assert "evil.com" not in r.headers["Location"]


def test_csrf_enforced(tmp_path):
    app = create_app({"TESTING": True, "ENFORCE_CSRF": True, "DATABASE": str(tmp_path / "c.db")})
    c = app.test_client()
    assert c.post("/login", data={"username": "admin", "password": "Admin@12345"}).status_code == 400


# ---------------------------------------------------------------- parking flow
def test_entry_exit_flow_api(client):
    login(client)
    r = client.post("/api/entry", json={"plate": "wb02 ab 1234", "vehicle_type": "car"})
    assert r.status_code == 201
    data = r.get_json()
    assert data["plate"] == "WB02AB1234" and data["slot"].startswith("C1-")

    # duplicate entry rejected
    assert client.post("/api/entry", json={"plate": "WB02AB1234", "vehicle_type": "car"}).status_code == 400

    q = client.get("/api/quote/WB02AB1234").get_json()
    assert q["fee"] == 0  # inside grace period

    out = client.post("/api/exit", json={"plate": "WB02AB1234"}).get_json()
    assert out["ticket_no"] == data["ticket_no"]

    # slot freed again
    slots = client.get("/api/slots").get_json()
    assert all(s["status"] == "free" for s in slots)


def test_invalid_plate_and_type(client):
    login(client)
    assert client.post("/api/entry", json={"plate": "!!", "vehicle_type": "car"}).status_code == 400
    assert client.post("/api/entry", json={"plate": "AB1234", "vehicle_type": "boat"}).status_code == 400


def test_lot_full(client):
    login(client)
    for i in range(4):
        assert client.post("/api/entry", json={"plate": f"TRK{i:04d}", "vehicle_type": "truck"}).status_code == 201
    r = client.post("/api/entry", json={"plate": "TRK9999", "vehicle_type": "truck"})
    assert r.status_code == 400 and "No free" in r.get_json()["error"]


def test_exit_unknown_vehicle(client):
    login(client)
    assert client.post("/api/exit", json={"plate": "NOPE1234"}).status_code == 400


def test_reservation_flow(client):
    login(client)
    r = client.post("/reservations", data={"plate": "RES1234", "vehicle_type": "car"}, follow_redirects=True)
    assert b"reserved for RES1234" in r.data
    # reserved slot must be used by the reserved vehicle
    ent = client.post("/api/entry", json={"plate": "RES1234", "vehicle_type": "car"}).get_json()
    assert ent["slot"] == "C1-01"
    # other car gets a different slot
    other = client.post("/api/entry", json={"plate": "OTH1234", "vehicle_type": "car"}).get_json()
    assert other["slot"] != "C1-01"


def test_reservation_blocks_slot_for_others(client):
    login(client)
    client.post("/reservations", data={"plate": "RES1234", "vehicle_type": "car"})
    other = client.post("/api/entry", json={"plate": "OTH1234", "vehicle_type": "car"}).get_json()
    assert other["slot"] != "C1-01"


def test_maintenance_slot_not_assigned(client):
    login(client)
    slots = client.get("/api/slots").get_json()
    first = next(s for s in slots if s["vehicle_type"] == "truck")
    client.post("/admin/slots", data={"action": "maintenance_on", "slot_id": first["id"]})
    for i in range(3):
        assert client.post("/api/entry", json={"plate": f"TRK{i:04d}", "vehicle_type": "truck"}).status_code == 201
    assert client.post("/api/entry", json={"plate": "TRK9999", "vehicle_type": "truck"}).status_code == 400


def test_audit_log_records_actions(client):
    login(client)
    client.post("/api/entry", json={"plate": "AUD1234", "vehicle_type": "bike"})
    r = client.get("/admin/audit")
    assert b"ENTRY" in r.data and b"LOGIN_OK" in r.data


def test_security_headers(client):
    r = client.get("/login")
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]

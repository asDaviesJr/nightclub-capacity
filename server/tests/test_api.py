"""API tests against the SQLite demo database (added in 2026)."""
import os
import sys

import pytest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SERVER_DIR)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DB_HOST", raising=False)
    import api.swen_344_db_utils as db
    monkeypatch.setattr(db, "SQLITE_PATH", str(tmp_path / "test.db"))
    db.exec_sql_file("club_schema.sql")
    import server
    server.app.config["TESTING"] = True
    return server.app.test_client()


def clubs(client):
    return {c["name"]: c for c in client.get("/clubs").get_json()}


def test_seed_data(client):
    data = clubs(client)
    assert set(data) == {"Club Arcane", "Club Underground", "Club Soda", "Studio 52"}
    assert data["Club Soda"]["max_occ"] == 20
    assert data["Club Soda"]["thres_occ"] == 12
    assert all(c["occupancy"] == 0 for c in data.values())


def test_add_and_subtract_occupancy(client):
    soda = clubs(client)["Club Soda"]["id"]
    client.put(f"/adding/{soda}")
    client.put(f"/adding/{soda}")
    client.put(f"/subtracting/{soda}")
    assert clubs(client)["Club Soda"]["occupancy"] == 1


def test_add_club_uses_80_percent_threshold_when_none_given(client):
    client.post("/clubs", json={"name": "Test Club", "city": "Rochester", "genre": "House", "max_occ": 50})
    added = clubs(client)["Test Club"]
    assert added["max_occ"] == 50
    assert added["thres_occ"] == 40


def test_update_club(client):
    arcane = clubs(client)["Club Arcane"]["id"]
    client.put(f"/clubs/{arcane}", json={"name": "Club Arcane", "city": "Baltimore",
                                         "genre": "Hip-Hop", "max_occ": 120, "thres_occ": 90})
    updated = clubs(client)["Club Arcane"]
    assert (updated["city"], updated["max_occ"], updated["thres_occ"]) == ("Baltimore", 120, 90)


def test_delete_club(client):
    studio = clubs(client)["Studio 52"]["id"]
    client.delete(f"/clubs?id={studio}")
    assert "Studio 52" not in clubs(client)

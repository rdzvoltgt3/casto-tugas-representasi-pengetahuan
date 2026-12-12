"""HTTP API tests (FastAPI TestClient)."""
from conftest import make_client

FULL = {"place": "kos", "room_area_m2": 9, "equipment": ["Equip_ResistanceBand", "Equip_AdjustableDumbbell"], "fasting": True,
        "train_time": "15:00", "level": "Difficulty_Beginner", "goals": ["Goal_StrengthMaintenance"], "injuries": ["Injury_LowerBackLumbarStrain"]}


def test_health_and_meta():
    c = make_client()
    h = c.get("/api/health").json()
    assert h["status"] == "ok" and h["exercises"] == 30
    m = c.get("/api/meta").json()
    assert {e["id"] for e in m["equipment"]} >= {"Equip_ResistanceBand", "Equip_AdjustableDumbbell"}
    assert len(m["goals"]) == 5 and len(m["injuries"]) == 4


def test_recommend_andi_matches_cq17():
    c = make_client()
    r = c.post("/api/recommend", json={**FULL, "equipment": ["Equip_ResistanceBand", "Equip_AdjustableDumbbell", "Equip_ExerciseMat", "Equip_SturdyChairOrBedEdge"],
                                       "floor_area_m2": 2.5, "ceiling_m": 2.5, "hours_until_rehydration": 5.0})
    assert r.status_code == 200
    rec = {x["id"] for x in r.json()["recommended"]}
    assert len(rec) == 16 and "Ex_BarbellBackSquat" not in rec      # same set as CQ17 for Andi
    assert r.json()["disclaimer"]


def test_recommend_validation_errors():
    c = make_client()
    assert c.post("/api/recommend", json={**FULL, "equipment": ["Equip_Treadmill"]}).status_code == 422
    assert c.post("/api/recommend", json={**FULL, "train_time": "25:00"}).status_code == 422
    assert c.post("/api/recommend", json={**FULL, "floor_area_m2": -1}).status_code == 422


def test_chat_session_continuity():
    c = make_client()
    a = c.post("/api/chat", json={"message": "kos 3x3"}).json()
    b = c.post("/api/chat", json={"session_id": a["session_id"], "message": "tanpa alat"}).json()
    assert a["session_id"] == b["session_id"] and b["slots"]["equipment"] == [] and b["asked"] == "fasting"
    assert c.post("/api/chat", json={"message": ""}).status_code == 422


def test_rate_limit():
    c = make_client(rate_limit_per_min=3)
    codes = [c.post("/api/chat", json={"message": "halo"}).status_code for _ in range(5)]
    assert codes[:3] == [200, 200, 200] and 429 in codes[3:]



def test_index_served():
    c = make_client()
    r = c.get("/")
    assert r.status_code == 200 and "CASTO" in r.text
    assert c.get("/static/app.js").status_code == 200

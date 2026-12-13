from datetime import datetime, timezone
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_cleared_athlete_gets_score():
    response = client.post(
        "/v1/readiness/evaluate",
        json={
            "athlete_id": "ATH-001",
            "hrv_ms": 82,
            "resting_hr_bpm": 52,
            "sleep_hours": 8.0,
            "movement_screen_score": 3,
            "pain_reported": False,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "CLEARED"
    assert body["readiness_score"] > 80
    assert body["triggered_rules"] == []


def test_pain_reported_fails_closed():
    response = client.post(
        "/v1/readiness/evaluate",
        json={
            "athlete_id": "ATH-002",
            "hrv_ms": 85,
            "resting_hr_bpm": 50,
            "sleep_hours": 8.5,
            "movement_screen_score": 3,
            "pain_reported": True,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "CLINICAL_REFERRAL_REQUIRED"
    assert body["readiness_score"] is None
    assert "RULE_001_PAIN_REPORTED" in body["triggered_rules"]


def test_zero_movement_score_fails_closed():
    response = client.post(
        "/v1/readiness/evaluate",
        json={
            "athlete_id": "ATH-003",
            "hrv_ms": 75,
            "resting_hr_bpm": 55,
            "sleep_hours": 7.5,
            "movement_screen_score": 0,
            "pain_reported": False,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "CLINICAL_REFERRAL_REQUIRED"
    assert body["readiness_score"] is None
    assert "RULE_002_ZERO_MOVEMENT_SCORE" in body["triggered_rules"]


def test_audit_hash_is_reproducible():
    fixed_time = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc).isoformat()
    payload = {
        "athlete_id": "ATH-004",
        "hrv_ms": 70,
        "resting_hr_bpm": 58,
        "sleep_hours": 7.0,
        "movement_screen_score": 2,
        "pain_reported": False,
        "recorded_at": fixed_time,
    }
    first = client.post("/v1/readiness/evaluate", json=payload).json()
    second = client.post("/v1/readiness/evaluate", json=payload).json()
    assert first["audit_hash"] == second["audit_hash"]
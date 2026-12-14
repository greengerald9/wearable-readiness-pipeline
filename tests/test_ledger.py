from app.domain.compliance import evaluate_readiness
from app.models.schemas import WearableReadinessInput
from app.persistence.ledger import AuditLedger


def test_ledger_records_and_lists_decision(tmp_path):
    ledger = AuditLedger(db_path=tmp_path / "test_ledger.db")
    payload = WearableReadinessInput(
        athlete_id="ATH-010",
        hrv_ms=80,
        resting_hr_bpm=52,
        sleep_hours=8.0,
        movement_screen_score=3,
        pain_reported=False,
    )
    decision = evaluate_readiness(payload)

    ledger.record_decision(decision)
    logs = ledger.list_decisions()

    assert len(logs) == 1
    assert logs[0]["status"] == "CLEARED"
    assert logs[0]["audit_hash"] == decision.audit_hash
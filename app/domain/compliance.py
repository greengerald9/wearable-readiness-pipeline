import hashlib
import json
from datetime import datetime, timezone

from app.models.schemas import ReadinessDecision, WearableReadinessInput

RULESET_VERSION = "cortexspi-v1.0"


def build_audit_hash(
    payload: WearableReadinessInput,
    status: str,
    readiness_score: float | None,
    triggered_rules: list[str],
) -> str:
    """Create a reproducible SHA-256 fingerprint of the exact inputs and decision."""
    canonical = {
        "ruleset_version": RULESET_VERSION,
        "input": payload.model_dump(mode="json"),
        "status": status,
        "readiness_score": readiness_score,
        "triggered_rules": triggered_rules,
    }
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def evaluate_readiness(payload: WearableReadinessInput) -> ReadinessDecision:
    """Fail-closed compliance check first, then deterministic readiness scoring."""
    triggered_rules: list[str] = []

    # 1. Fail-closed non-clinical boundary: pain or score 0 always routes out
    if payload.pain_reported:
        triggered_rules.append("RULE_001_PAIN_REPORTED")
    if payload.movement_screen_score == 0:
        triggered_rules.append("RULE_002_ZERO_MOVEMENT_SCORE")

    if triggered_rules:
        status = "CLINICAL_REFERRAL_REQUIRED"
        score = None
    else:
        # 2. Deterministic performance readiness score (0-100)
        hrv_component = min(payload.hrv_ms / 100.0, 1.0) * 35.0
        sleep_component = min(payload.sleep_hours / 8.0, 1.0) * 30.0
        rhr_component = max(0.0, min((90 - payload.resting_hr_bpm) / 40.0, 1.0)) * 15.0
        movement_component = (payload.movement_screen_score / 3.0) * 20.0
        score = round(hrv_component + sleep_component + rhr_component + movement_component, 1)

        # 3. Performance threshold rules
        if payload.sleep_hours < 6.0:
            triggered_rules.append("RULE_003_LOW_SLEEP")
        if payload.movement_screen_score == 1:
            triggered_rules.append("RULE_004_MOVEMENT_LIMITATION")
        if score < 65.0:
            triggered_rules.append("RULE_005_LOW_READINESS_SCORE")

        status = "MODIFIED" if triggered_rules else "CLEARED"

    audit_hash = build_audit_hash(payload, status, score, triggered_rules)

    return ReadinessDecision(
        athlete_id=payload.athlete_id,
        status=status,
        readiness_score=score,
        triggered_rules=triggered_rules,
        audit_hash=audit_hash,
        evaluated_at=datetime.now(timezone.utc),
    )
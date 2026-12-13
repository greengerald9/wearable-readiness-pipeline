from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field


class WearableReadinessInput(BaseModel):
    athlete_id: str = Field(..., min_length=1, examples=["ATH-001"])
    hrv_ms: float = Field(..., ge=10, le=250, description="Heart rate variability in ms")
    resting_hr_bpm: int = Field(..., ge=30, le=120, description="Resting heart rate")
    sleep_hours: float = Field(..., ge=0, le=24, description="Total sleep duration")
    movement_screen_score: int = Field(..., ge=0, le=3, description="Cortex baseline score (0-3)")
    pain_reported: bool = Field(..., description="True if any pain was reported during screening")
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ReadinessDecision(BaseModel):
    athlete_id: str
    status: Literal["CLEARED", "MODIFIED", "CLINICAL_REFERRAL_REQUIRED"]
    readiness_score: float | None
    triggered_rules: list[str]
    audit_hash: str
    evaluated_at: datetime
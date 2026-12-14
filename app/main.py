from fastapi import FastAPI

from app.domain.compliance import evaluate_readiness
from app.models.schemas import ReadinessDecision, WearableReadinessInput
from app.persistence.ledger import AuditLedger

app = FastAPI(
    title="Wearable Readiness & Compliance Pipeline",
    version="0.2.0",
)

ledger = AuditLedger()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "wearable-readiness-pipeline"}


@app.post("/v1/readiness/evaluate", response_model=ReadinessDecision)
def evaluate(payload: WearableReadinessInput) -> ReadinessDecision:
    decision = evaluate_readiness(payload)
    ledger.record_decision(decision)
    return decision


@app.get("/v1/audit/logs")
def audit_logs(limit: int = 50) -> list[dict]:
    return ledger.list_decisions(limit=limit)
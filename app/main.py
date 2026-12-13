from fastapi import FastAPI

from app.domain.compliance import evaluate_readiness
from app.models.schemas import ReadinessDecision, WearableReadinessInput

app = FastAPI(
    title="Wearable Readiness & Compliance Pipeline",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "wearable-readiness-pipeline"}


@app.post("/v1/readiness/evaluate", response_model=ReadinessDecision)
def evaluate(payload: WearableReadinessInput) -> ReadinessDecision:
    return evaluate_readiness(payload)
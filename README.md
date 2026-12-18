# Wearable Readiness & Compliance Pipeline

A governed decision-support API that turns athlete wearable data into an auditable readiness decision. It uses fail-closed safety rules and a tamper-evident audit trail, and it is deployed on **Microsoft Azure Container Apps**.

**Live demo**
- Dashboard: https://readiness-dashboard.bravetree-4bbec2bc.westus2.azurecontainerapps.io
- API docs: https://readiness-api.bravetree-4bbec2bc.westus2.azurecontainerapps.io/docs
- 2-minute demo video: [youtu.be/4XnVXWk6DJs](https://youtu.be/4XnVXWk6DJs)

> Performance decision support only, not a medical device. Any pain report or a zero movement score routes the athlete to a qualified clinician.

## The problem
Wearables produce a lot of data, but teams need a decision they can trust and defend: is this athlete cleared, modified, or referred? In regulated, high-stakes settings that decision must be **explainable, safe by default, and auditable**.

## Architecture

```mermaid
flowchart LR
    U[Coach / Practitioner] --> D[Streamlit Dashboard<br/>Azure Container App]
    D -->|HTTPS JSON| A[FastAPI Readiness API<br/>Azure Container App]
    A --> V[Pydantic validation]
    V --> R[Compliance engine<br/>fail-closed rules]
    R --> H[SHA-256 audit hash]
    H --> L[(Append-only audit ledger<br/>SQLite)]
    G[GitHub Actions CI<br/>pytest] -.-> A
    C[Azure Container Registry] -.-> A
    C -.-> D
```

## How a decision is made
1. **Validate.** Pydantic rejects impossible values (for example, HRV outside 10 to 250 ms) before any logic runs.
2. **Safety rules first (fail closed).** If either of these fires, the result is `CLINICAL_REFERRAL_REQUIRED` and no score is given:
   - `RULE_001_PAIN_REPORTED`
   - `RULE_002_ZERO_MOVEMENT_SCORE`
3. **Score.** A weighted readiness score from 0 to 100: HRV 35%, sleep 30%, resting HR 15%, movement quality 20%.
4. **Performance rules.** Any of these sets the status to `MODIFIED`; otherwise it is `CLEARED`:
   - `RULE_003_LOW_SLEEP` (under 6 hours)
   - `RULE_004_MOVEMENT_LIMITATION` (movement score of 1)
   - `RULE_005_LOW_READINESS_SCORE` (score under 65)
5. **Audit.** The ruleset version, inputs and outcome are hashed with SHA-256 and written to an append-only ledger.

## Key design decisions
| Decision | Why |
|---|---|
| Fail closed | When safety is uncertain, the system refers to a clinician instead of guessing. |
| Rules before score | A high score can never override a safety flag. |
| Reproducible SHA-256 hash | The same input and ruleset always give the same hash, so any decision can be verified later. |
| Versioned ruleset (`cortexspi-v1.0`) | Every decision records which rules produced it. |
| Append-only ledger | Decisions are recorded, never edited. |
| One container image, two apps | The API and dashboard ship together and deploy consistently. |

## Tech stack
Python 3.12, FastAPI, Pydantic v2, Streamlit, SQLite, pytest, GitHub Actions, Docker, Azure Container Registry, Azure Container Apps.

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload            # API on http://127.0.0.1:8000/docs
streamlit run dashboard/app.py           # Dashboard on http://localhost:8501 (second terminal)
python -m pytest -v                      # Tests
```

## Deploy to Azure
```bash
az containerapp env create --name cortex-env --resource-group rg-cortex-readiness --location westeurope --logs-destination none
az containerapp up --name readiness-api --resource-group rg-cortex-readiness --environment cortex-env --source . --ingress external --target-port 8000
```
The dashboard runs from the same image with the `streamlit` start command and `API_URL` pointing at the API.

## Known limitations and next steps
- The SQLite ledger lives inside the container, so it resets on redeploy. Next: Azure SQL or Cosmos DB.
- No authentication yet. Next: Microsoft Entra ID.
- Next: Application Insights monitoring and infrastructure as code (Bicep).

## Author
**Gerald Green**, Applied Azure AI Engineer (AI-102) and performance & wearables specialist. Founder of Cortex.

MIT License

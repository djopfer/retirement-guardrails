import os
from typing import Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from src.engine import load_history, guardrail_snapshot

app = FastAPI(title="Retirement Guardrails API", version="0.1.0")
DATA_PATH = os.getenv("HISTORICAL_DATA_PATH", "data/historical_returns.csv")
hist = load_history(DATA_PATH)

class GuardrailRequest(BaseModel):
    portfolio: float = Field(gt=0)
    years_remaining: int = Field(gt=0)
    allocation: Dict[str, float]
    target_success: float = 0.90
    lower_success: float = 0.70
    upper_success: float = 1.00
    expense_ratio: float = 0.001

@app.get("/health")
def health(): return {"status": "ok"}

@app.post("/calculate")
def calculate(req: GuardrailRequest):
    try:
        return guardrail_snapshot(hist, req.portfolio, req.years_remaining, req.allocation,
                                  req.target_success, req.lower_success, req.upper_success,
                                  req.expense_ratio)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

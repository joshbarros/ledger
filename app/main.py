from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.ledger import Ledger

app = FastAPI(title="Ledger", version="0.1.0")
ledger = Ledger()


class UsageEvent(BaseModel):
    account: str
    units: int = 1


class WebhookEvent(BaseModel):
    type: str
    data: dict = {}


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "ledger"}


@app.post("/usage")
def usage(event: UsageEvent) -> dict:
    return ledger.record(event.account, event.units)


@app.get("/invoice")
def invoice(account: str) -> dict:
    return ledger.invoice(account)


@app.post("/webhook")
def webhook(event: WebhookEvent) -> dict:
    return ledger.webhook(event.model_dump())

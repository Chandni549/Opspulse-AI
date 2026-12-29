from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from graph_agent import graph

app = FastAPI(title="OpsPulse AI API", version="0.1.0")


class TriageRequest(BaseModel):
    ticket_text: str
    approved: Optional[bool] = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
def get_status(result: dict, ticket_text: str) -> str:
    if result.get("needs_approval") and result.get("approved") is None:
        return "pending_approval"

    if result.get("approved") is False:
        return "rejected"

    text = ticket_text.lower()
    if any(word in text for word in ["server down", "website down", "outage", "500 error"]):
        return "escalated"

    db_info = (result.get("db_info") or "").lower()
    if result.get("order_id") and any(
        word in db_info for word in ["not found", "no record", "does not exist", "not exist"]
    ):
        return "escalated"
    not_received = ["nahi aaya", "nahi mila", "not received", "not delivered", "did not receive"]
    if "delivered" in db_info and any(word in text for word in not_received):
        return "escalated"

    return "resolved"

@app.post("/triage")
def triage_ticket(req: TriageRequest) -> dict:
    result = graph.invoke(
        {
            "ticket_text": req.ticket_text,
            "approved": req.approved,
        }
    )
    return {
        "order_id": result.get("order_id"),
        "priority": result.get("priority"),
        "db_info": result.get("db_info"),
        "rag_policy": result.get("rag_policy"),
        "needs_approval": result.get("needs_approval"),
        "approved": result.get("approved"),
        "final_reply": result.get("final_reply"),
        "status":get_status(result, req.ticket_text)
    }
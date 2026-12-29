
import os
import re
from typing import Optional, TypedDict

import joblib
import requests
from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from mcp_server import get_order_status, search_sop

load_dotenv()


class IncidentState(TypedDict):
    ticket_text: str
    order_id: Optional[str]
    priority: str
    db_info: str
    rag_policy: str
    needs_approval: bool
    approved: Optional[bool]
    final_reply: str


def ml_triage_node(state: IncidentState) -> dict:
    vectorizer, model = joblib.load("triage_model.joblib")

    pred = model.predict(
        vectorizer.transform([state["ticket_text"]])
    )[0]

    match = re.search(r"\b(\d{4,})\b", state["ticket_text"])
    order_id = match.group(1) if match else None

    return {
        "priority": str(pred),
        "order_id": order_id
    }


def lookup_node(state: IncidentState) -> dict:
    db_info = (
        get_order_status(state["order_id"])
        if state["order_id"]
        else "No order ID found."
    )

    rag_policy = search_sop(state["ticket_text"])

    amt_match = re.search(r"Amount=(\d+)", db_info)
    amount = int(amt_match.group(1)) if amt_match else 0

    text = state["ticket_text"].lower()
    needs_approval = (
        ("FAILED" in db_info and amount > 500)
        or any(word in text for word in [
                        "wrong", "galat", "replacement",
            "damaged", "broken", "defective", "toota", "kharab",
        ])
    )
    return {
        "db_info": db_info,
        "rag_policy": rag_policy,
        "needs_approval": needs_approval,
    }



def draft_reply_node(state: IncidentState) -> dict:

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    text = state["ticket_text"].lower()
    if any(word in text for word in ["server down", "website down", "outage", "500 error"]):
        fallback = (
            "We're sorry for the inconvenience. Our team is aware of the "
            "technical issue and is working to restore the service as soon as possible."
        )
    elif "not found" in state["db_info"].lower():
        fallback = (
            "Thank you for contacting us. We could not find this order in our "
            "system, so please verify the order ID and we will assist you further."
        )
    else:
        fallback = (
            "Thank you for contacting us. "
            "We're checking your order details and will assist you shortly."
        )

    if not api_key or api_key == "your_gemini_api_key_here":
        print("Gemini API key is missing.")
        return {"final_reply": fallback}

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-3.5-flash-lite:generateContent"
    )

    headers = {
        "x-goog-api-key": api_key
    }

    # Prompt must be defined before making the API request
    prompt = f"""
You are a professional e-commerce customer support assistant.

Generate a short, friendly and professional customer-facing chat reply.

Customer Complaint:
{state['ticket_text']}

Order Details:
{state['db_info']}

Relevant Policy:
{state['rag_policy']}

Internal Priority:
{state['priority']}

Approval Required:
{state['needs_approval']}

Approved:
{state['approved']}

Important Instructions:

1. Respond according to the actual customer complaint.
2. Use INR (₹) for all monetary amounts.
3. Never invent tracking IDs, delivery dates or ETA.
4. Never claim a refund has been processed unless confirmed.
5. Do not mention refund rejection unless the customer requested a refund.
6. Explain the actual order and payment status accurately.
7. Follow the retrieved SOP.
8. If order details are unavailable, ask the customer to verify them.
9. Keep the response within 3-5 sentences.
10. Use a friendly, natural and professional conversational tone.
11. Do not include email subject lines, formal greetings or signatures.
12. Never expose internal system information.
13. Do not include Priority, Policy, Approval Required or Approved.
14. Do not invent information that is not available in the order details.
15. If Approved is False, politely say the refund could not be approved at this time and our team will review and contact the customer. Never say the refund is processed.
16. If it is a server or website outage, do not ask for email, order ID or order details. Just apologise and say the technical team is working on it.
Return ONLY the customer-facing chat message.
17. Never say a refund or replacement is approved unless Approved is True. If Approval Required is True and Approved is None, say the request has been forwarded to our team for review.
18. Do not convert a replacement request into a refund unless the customer asked for a refund.
19. Approved True only means the request is approved. Never say a refund is processed. Say the request is approved and our team will arrange the next step.
20. Never mention an amount unless it is given in the order details. Never write ₹ without a number after it.
21. If the customer says the order was not received but the system shows delivered, acknowledge both. Do not present the system record as the final truth. Say the delivery will be investigated.
22. If Approved is False, clearly say the request could not be approved. Do not say it is forwarded for review. Apologise and offer other help.
23. Do not claim the team is already aware or already working on it. Say the issue has been escalated to the technical team.
24. Never say you approved the request. Say the request has been approved.
"""

    try:
        res = requests.post(
            url,
            headers=headers,
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ]
            },
            timeout=20,
        )

        res.raise_for_status()

        data = res.json()

        candidates = data.get("candidates", [])

        if not candidates:
            print("Gemini returned no candidates:", data)
            return {"final_reply": fallback}

        parts = candidates[0].get("content", {}).get("parts", [])

        
        reply_text = "".join(
            part.get("text", "") for part in parts
        ).strip()

        if not reply_text:
            print("Gemini returned an empty response.")
            return {"final_reply": fallback}

        return {"final_reply": reply_text}

    except requests.exceptions.HTTPError:
        print("Gemini HTTP Error:", res.status_code)
        print("Error Details:", res.text)
        return {"final_reply": fallback}

    except requests.exceptions.RequestException as e:
        print("Gemini Connection Error:", str(e))
        return {"final_reply": fallback}

    except Exception as e:
        print("Gemini API Error:", str(e))
        return {"final_reply": fallback}


def route_after_lookup(state: IncidentState) -> str:

    if state["needs_approval"] and state.get("approved") is None:
        return END

    return "draft_reply"


# LangGraph workflow

builder = StateGraph(IncidentState)

builder.add_node("ml_triage", ml_triage_node)
builder.add_node("lookup", lookup_node)
builder.add_node("draft_reply", draft_reply_node)

builder.add_edge(START, "ml_triage")
builder.add_edge("ml_triage", "lookup")

builder.add_conditional_edges(
    "lookup",
    route_after_lookup,
    {
        "draft_reply": "draft_reply",
        END: END
    },
)

builder.add_edge("draft_reply", END)

graph = builder.compile()


if __name__ == "__main__":

    print("--- Case 1: Approval pending ---")

    out1 = graph.invoke(
        {
            "ticket_text": "Order 1045 payment deducted but order failed",
            "approved": None,
        }
    )

    print(out1)

    print("\n--- Case 2: Approved by human ---")

    out2 = graph.invoke(
        {
            "ticket_text": "Order 1045 payment deducted but order failed",
            "approved": True,
        }
    )

    print(out2)

    print("\n--- Case 3: Rejected by human ---")

    out3 = graph.invoke(
        {
            "ticket_text": "Order 1045 payment deducted but order failed",
            "approved": False,
        }
    )

    print(out3["final_reply"])
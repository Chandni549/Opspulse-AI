
import sqlite3
import joblib
import numpy as np

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP

mcp = FastMCP("OpsPulseTools")


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Fetch payment status, order status, and amount for an order_id."""
    conn = sqlite3.connect("opspulse.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT payment_status, order_status, amount FROM orders WHERE order_id = ?",
        (order_id,),
    )

    row = cur.fetchone()
    conn.close()

    if not row:
        return f"Order {order_id} not found."

    return f"Payment={row[0]}, Order={row[1]}, Amount={row[2]}"


@mcp.tool()
def search_sop(query: str) -> str:
    """Find the most relevant company SOP for a customer complaint."""

    store = joblib.load("rag_store.joblib")
    docs = store["docs"]

    query_lower = query.lower()

    # Identify the complaint category
    tracking_keywords = [
        "tracking", "track order", "where is my order",
        "delivery", "shipment", "delivery status",
        "delivered", "dispatch", "eta"
    ]

    refund_keywords = [
        "refund", "payment deducted", "money deducted",
        "order failed", "payment failed", "double payment",
        "payment issue"
    ]

    # Select the relevant SOP by complaint type
    selected_title = None

    if any(word in query_lower for word in tracking_keywords):
        selected_title = "Delivery Tracking SOP"

    elif any(word in query_lower for word in refund_keywords):
        selected_title = "Refund Approval Policy"

    # Return the matching document if available
    if selected_title:
        for doc in docs:
            if doc["title"].lower() == selected_title.lower():
                return f"[{doc['title']}] {doc['text']}"

        return f"No matching SOP document found for: {selected_title}"

    # Avoid selecting a random SOP for unrelated complaints
    if any(word in query_lower for word in [
        "server down", "500 error", "critical outage",
        "server error", "system outage"
    ]):
        return "No technical incident SOP is currently available."

    # Semantic search for other queries
    q_vec = store["vectorizer"].transform([query]).toarray()[0]
    scores = store["matrix"] @ q_vec

    best_idx = int(np.argmax(scores))
    best_score = float(scores[best_idx])

    if best_score < 0.15:
        return "No relevant SOP found for this complaint."

    doc = docs[best_idx]

    return f"[{doc['title']}] {doc['text']}"


if __name__ == "__main__":
    mcp.run()

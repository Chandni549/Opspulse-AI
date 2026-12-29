import json
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

docs = [
    {
        "id": "sop_refund",
        "title": "Refund Approval Policy",
        "text": "If payment status is SUCCESS and order status is FAILED, refunds above 500 INR require human engineer approval.",
    },
    {
        "id": "sop_delivery",
        "title": "Delivery Tracking SOP",
        "text": "For delivered or in-transit orders without payment failure, share tracking ID and ETA without refund.",
    },
]

vectorizer = TfidfVectorizer()
matrix = vectorizer.fit_transform([d["text"] for d in docs]).toarray()

joblib.dump({"docs": docs, "vectorizer": vectorizer, "matrix": matrix}, "rag_store.joblib")
print(json.dumps({"indexed_docs": len(docs)}, indent=2))
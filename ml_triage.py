import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

texts = [
    # P1 - urgent
    "payment deducted but order failed",
    "money debited twice help urgent",
    "server down 500 error critical",
    "payment successful but order not placed",
    "charged twice for same order refund immediately",
    "app crashing cannot place order urgent",
    "account hacked someone placed order",
    "order failed amount deducted not refunded",
    "website down checkout not working",
    "double payment deducted please help urgently",
    # P2 - medium
    "where is my order tracking",
    "order delivered but item missing",
    "refund status not received yet",
    "wrong item delivered instead of ordered",
    "product damaged received broken item",
    "delivery delayed by two days",
    "tracking not updated since yesterday",
    "item missing from package",
    "refund initiated but not credited",
    "order is late when will it arrive",
    # P3 - low
    "how to change delivery address",
    "how to download invoice for order",
    "what is return policy for shoes",
    "how to apply coupon code",
    "change phone number in account",
    "how to cancel subscription",
    "invoice copy needed for reimbursement",
    "how to update email address",
    "offer details for upcoming sale",
    "how to add new address in profile",
]
labels = ["P1"] * 10 + ["P2"] * 10 + ["P3"] * 10

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

model = LogisticRegression(max_iter=1000, class_weight="balanced")
model.fit(X, labels)

joblib.dump((vectorizer, model), "triage_model.joblib")
print("triage_model.joblib saved!")
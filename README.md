# OpsPulse AI – Incident & Support Triage System

OpsPulse AI is an AI-powered incident and customer support ticket triage system designed to automate ticket analysis, priority classification, order lookup, and customer response generation.

It combines Machine Learning, RAG, LangGraph, MCP-style tools, and Gemini AI to make support workflows faster and more efficient while keeping human approval in the loop for high-risk refund and replacement decisions.

**Live Demo:** [https://opspulse-ai-rbca.onrender.com/]

> Note: Hosted on Render free tier, so the first load may take 30-50 seconds to wake up.

## 🚀 Key Features

- **Smart Ticket Classification:** Automatically classifies support tickets into P1, P2, and P3 priorities using Machine Learning.
- **Order Lookup:** Retrieves order and payment details from an SQLite database.
- **SOP Retrieval:** Finds relevant Standard Operating Procedures using TF-IDF-based retrieval.
- **Human-in-the-Loop Approval:** Requires human approval for high-value refunds and damaged or replacement requests.
- **AI Reply Generation:** Generates customer responses using Google Gemini API.
- **Interactive Dashboard:** Streamlit interface with scenario presets, recent runs, and ticket analysis.
- **API Integration:** FastAPI backend manages requests and LangGraph workflow execution.


## 📸 Project Preview
![OpsPulse AI Dashboard](screenshots/Dashboard.png)




## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Frontend dashboard |
| FastAPI | Backend API |
| LangGraph | AI workflow orchestration |
| Scikit-learn | ML-based ticket classification |
| TF-IDF | SOP retrieval |
| SQLite | Order database |
| MCP-style Tools | Order lookup and SOP search |
| Google Gemini API | AI response generation |

## ⚙️ Project Workflow

1. User submits a support ticket through the dashboard.
2. ML model predicts the ticket priority.
3. System extracts the order ID and retrieves order details.
4. RAG retrieves the relevant support policy.
5. High-value refund and replacement cases are sent for human approval.
6. Gemini generates a suitable customer response.
7. Results are displayed on the dashboard.

## 📂 Project Structure

```text
OpsPulse-AI/
│
├── screenshots/
│   └── Dashboard.png
├── app.py
├── api.py
├── db_setup.py
├── graph_agent.py
├── mcp_server.py
├── ml_triage.py
├── rag_setup.py
├── opspulse.db
├── triage_model.joblib
├── rag_store.joblib
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 💻 Installation & Setup

**1. Clone the repository**
```bash
git clone https://github.com/Chandni549/Opspulse-AI.git
cd OpsPulse-AI
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure environment variables**

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

**4. Initialize database, RAG and ML model**
```bash
python db_setup.py
python rag_setup.py
python ml_triage.py

```
This step is optional, as the database and trained models are already included.

**5. Start FastAPI backend**
```bash
uvicorn api:app --reload
```

**6. Run Streamlit frontend**

Open another terminal:

```bash
streamlit run app.py
```

## 🎯 Project Objective

The main objective of OpsPulse AI is to simplify customer support operations through intelligent ticket classification, automated information retrieval, AI-generated responses, and human-supervised decisions.

## 🔮 Future Scope

- Improve ML classification with larger datasets.
- Expand the SOP knowledge base.
- Add persistent ticket history.
- Improve API testing and deployment.
- Enhance monitoring and analytics.

## 👩‍💻 Author

**Chandni Kose**

B.Tech CSE Student | Aspiring AI/ML Engineer

Project: OpsPulse AI – Incident & Support Triage System
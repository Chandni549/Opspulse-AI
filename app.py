import os
import json
from datetime import datetime
from html import escape

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="OpsPulse AI | Incident Command", page_icon="⚡", layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;700&family=Manrope:wght@400;500;700&display=swap');
.stApp {background:#06181b; color:#e8edf7; font-family:'Manrope',sans-serif;}
.block-container {max-width:1120px; padding-top:3.5rem;}
h1,h2,h3 {font-family:'Sora',sans-serif !important; color:#f7f9fc !important;}
[data-testid="stSidebar"] {background:#0a2327; border-right:1px solid #17464a;}
[data-testid="stSidebar"] *, label, [data-testid="stCaptionContainer"] {color:#c5cee0 !important;}
textarea {background:#041113 !important; color:#f7f9fc !important; font-size:1rem !important;}
.stButton button {border-radius:10px; border:1px solid #245a5e; background:#0f3035; color:#e8edf7; font-weight:700; transition:.15s;}
.stButton button:hover {border-color:#ff8a5b; color:#fff; transform:translateY(-1px);}
.stButton button[kind="primary"] {background:#ff7a48; border-color:#ff7a48; color:#fff;}
.stButton button:focus-visible {outline:2px solid #ffc2a6;}
.head {display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem; margin-bottom:1rem;}
.head h1 {margin:0; padding:0; font-size:2rem;}
.muted {color:#94a1bb; font-size:.9rem;}
.badge {display:inline-block; padding:.3rem .8rem; border-radius:99px; font-weight:700; font-size:.82rem; border:1px solid currentColor;}
.ok {color:#4ade9f;} .warn {color:#fbbf4a;} .bad {color:#ff7b81;}
/* Signature element: the pipeline rail */
.rail {display:flex; margin:1.4rem 0;}
.node {flex:1; text-align:center; position:relative; font-size:.84rem; color:#7885a1;}
.node:before {content:""; position:absolute; top:15px; left:-50%; width:100%; height:2px; background:#205055;}
.node:first-child:before {display:none;}
.dot {position:relative; width:32px; height:32px; line-height:28px; margin:0 auto .4rem; border-radius:50%; background:#06181b; border:2px solid #205055; font-weight:700;}
.node.done {color:#e8edf7;} .node.done:before {background:#4ade9f;}
.node.done .dot {border-color:#4ade9f; color:#4ade9f;}
.node.wait {color:#fbbf4a;} .node.wait .dot {border-color:#fbbf4a; box-shadow:0 0 0 6px rgba(251,191,74,.15);}
.node.bad {color:#ff7b81;} .node.bad .dot {border-color:#ff7b81; color:#ff7b81;}
.card {background:#0c292e; border:1px solid #1b4a50; border-radius:14px; padding:1rem 1.2rem; margin-bottom:.8rem; overflow-wrap:anywhere;}
.big {font-family:'Sora',sans-serif; font-size:1.35rem; font-weight:700; margin-top:.3rem;}
/* Dark text on the coral button keeps it readable */
.stButton button[kind="primary"], .stButton button[kind="primary"] * {color:#1b0b04 !important;}
.stApp {background:radial-gradient(circle at 85% 0%, #0f4a4c 0%, #06181b 55%);}

/* Hover effects */
.card {transition:transform .25s, box-shadow .25s, border-color .25s;}
.card:hover {transform:perspective(700px) rotateX(7deg) rotateY(-7deg) translateY(-6px); border-color:#2ee6cf; box-shadow:12px 18px 30px rgba(0,0,0,.45);}
.stButton button {box-shadow:0 4px 0 #031012;}
.stButton button:hover {transform:translateY(-3px); box-shadow:0 7px 0 #031012, 0 10px 22px rgba(46,230,207,.25);}
.stButton button:active {transform:translateY(3px); box-shadow:0 1px 0 #031012;}
.stButton button:disabled {opacity:.45; transform:none;}
.node .dot {transition:transform .5s;}
.node:hover .dot {transform:rotateY(360deg) scale(1.2);}

/* 3D animations */
@keyframes spin {from {transform:rotateX(-20deg) rotateY(0);} to {transform:rotateX(-20deg) rotateY(360deg);}}
@keyframes flipIn {from {opacity:0; transform:perspective(700px) rotateX(-70deg);} to {opacity:1; transform:perspective(700px) rotateX(0);}}
@keyframes pulse {50% {box-shadow:0 0 0 12px rgba(251,191,74,0);}}
.scene {width:64px; height:64px; perspective:400px; margin-right:1.2rem;}
.cube {width:44px; height:44px; margin:10px; position:relative; transform-style:preserve-3d; animation:spin 8s linear infinite;}
.cube span {position:absolute; inset:0; border:2px solid #2ee6cf; background:rgba(46,230,207,.14); border-radius:6px;}
.cube span:nth-child(1) {transform:translateZ(22px);}
.cube span:nth-child(2) {transform:rotateY(180deg) translateZ(22px);}
.cube span:nth-child(3) {transform:rotateY(90deg) translateZ(22px); border-color:#ff8a5b;}
.cube span:nth-child(4) {transform:rotateY(-90deg) translateZ(22px); border-color:#ff8a5b;}
.cube span:nth-child(5) {transform:rotateX(90deg) translateZ(22px);}
.cube span:nth-child(6) {transform:rotateX(-90deg) translateZ(22px);}
.rail .node {animation:flipIn .6s both;}
.rail .node:nth-child(2) {animation-delay:.12s;}
.rail .node:nth-child(3) {animation-delay:.24s;}
.rail .node:nth-child(4) {animation-delay:.36s;}
.rail .node:nth-child(5) {animation-delay:.48s;}
.node.wait .dot {animation:pulse 1.6s infinite;}
@media (prefers-reduced-motion: reduce) {* {animation:none !important; transition:none !important;}}
/* Top bar */
[data-testid="stHeader"] {background:#06181b !important;}
[data-testid="stAppDeployButton"], .stDeployButton {display:none !important;}
[data-testid="stHeader"] button, [data-testid="stMainMenu"] svg {color:#e8edf7 !important;}
textarea::placeholder {color:#7f9da0 !important; opacity:1;}
[data-testid="stSidebarUserContent"] {
    padding-top: 1rem;
}
[data-testid="stSidebarUserContent"] {
    padding-top: 0 !important;
    margin-top: -2.5rem !important;
}
</style>
""",
    unsafe_allow_html=True,
)

PRESETS = {
    ":material/credit_card: Refund approval (1045)": "Order 1045 payment deducted but order failed",
    ":material/local_shipping: Delivery tracking (1046)": "Order 1046 where is my tracking",
    ":material/search_off: Missing order (9999)": "Order 9999 payment issue",
    ":material/dns: Critical outage": "Server down 500 error critical",
}

st.session_state.setdefault("result", None)
st.session_state.setdefault("result_ticket", "")
st.session_state.setdefault("history", [])
st.session_state.setdefault("ticket_input", PRESETS[":material/credit_card: Refund approval (1045)"])


def set_ticket(text):
    st.session_state.ticket_input = text
    st.session_state.result = None


def open_run(item):
    st.session_state.ticket_input = item["ticket"]
    st.session_state.result_ticket = item["ticket"]
    st.session_state.result = item["data"]


def check_api_health():
    try:
        return requests.get(f"{API_URL}/health", timeout=30).status_code == 200
    except requests.RequestException:
        return False


def run_triage(ticket, approved):
    try:
        with st.spinner("Analysing ticket..."):
            res = requests.post(
                f"{API_URL}/triage",
                json={"ticket_text": ticket, "approved": approved},
                timeout=30,
            )
            res.raise_for_status()
            data = res.json()
    except (requests.RequestException, ValueError) as exc:
        st.error(f"Could not complete triage. Check the backend and try again. ({exc})")
        return
    st.session_state.result = data
    st.session_state.result_ticket = ticket
    st.session_state.history.insert(
        0, {"ticket": ticket, "data": data, "time": datetime.now().strftime("%H:%M")}
    )
    del st.session_state.history[8:]
    st.rerun()


def card(title, value, cls=""):
    st.markdown(
        f'<div class="card"><div class="muted">{title}</div>'
        f'<div class="{cls}">{escape(str(value))}</div></div>',
        unsafe_allow_html=True,
    )


api_online = check_api_health()

with st.sidebar:
    st.markdown("## ⚡ OpsPulse")
    cls, text = ("ok", "● API online") if api_online else ("bad", "● API offline")
    st.markdown(f'<span class="badge {cls}">{text}</span>', unsafe_allow_html=True)

    st.markdown("### Try a scenario")
    for label, sample in PRESETS.items():
        st.button(label, on_click=set_ticket, args=(sample,), width="stretch")

    st.markdown("### Recent runs")
    if not st.session_state.history:
        st.caption("Run a ticket and it will appear here.")
    for i, item in enumerate(st.session_state.history):
        d = item["data"]
        st.button(
            f"{item['time']}  |  {d.get('order_id') or 'No order'}  |  {d.get('priority') or 'N/A'}",
            key=f"run_{i}",
            help=item["ticket"],
            on_click=open_run,
            args=(item,),
            width="stretch",
        )

st.markdown(
    """<div class="head"><div style="display:flex;align-items:center"><div class="scene"><div class="cube"><span></span><span></span><span></span><span></span><span></span><span></span></div></div><div><h1>Incident command</h1>
<div class="muted">Triage support tickets with LangGraph, MCP, RAG and human approval.</div></div></div>
<span class="badge warn">🛡️ Human approval guardrail on</span></div>""",
    unsafe_allow_html=True,
)

if not api_online:
    st.warning("Backend is waking up (the free tier sleeps when idle). Wait about a minute, then refresh.")
ticket = st.text_area(
    "Customer or incident ticket",
    key="ticket_input",
    height=110,
    placeholder="Describe the issue. Add the order ID if you have one.",
)

c1, c2, _ = st.columns([2, 1, 4])
run = c1.button(
    "⚡ Run triage",
    type="primary",
    width="stretch",
    disabled=not api_online or not ticket.strip(),
)
c2.button("Clear", on_click=set_ticket, args=("",), width="stretch")

if run:
    run_triage(ticket.strip(), None)

res = st.session_state.result
if not res:
    st.info("Pick a scenario from the sidebar or type a ticket, then select **Run triage**.")
    st.stop()

status = res.get("status") or "unknown"
priority = res.get("priority") or "N/A"
pending = status == "pending_approval"
reply = res.get("final_reply")

steps = [
    ("Triage", "done"),
    ("Order lookup", "done"),
    ("Policy match", "done"),
    ("Approval", "wait" if pending else "bad" if status == "rejected" else "done" if res.get("needs_approval") else ""),
    ("Resolution", "done" if status == "resolved" else "wait" if status == "escalated" else "bad" if status == "rejected" else ""),
]
rail = "".join(
    f'<div class="node {state}"><div class="dot">{"✓" if state == "done" else "✖" if state == "bad" else "!" if state == "wait" else n}</div>{name}</div>'
    for n, (name, state) in enumerate(steps, 1)
)
st.markdown(f'<div class="rail">{rail}</div>', unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)
with m1:
    card("Order ID", res.get("order_id") or "N/A", "big")
with m2:
    card("Priority", priority, "big bad" if priority == "P1" else "big ok")
with m3:
    status_cls = "big ok" if status == "resolved" else "big bad" if status == "rejected" else "big warn"
    card("Status", status.replace("_", " ").capitalize(), status_cls)
with m4:
    card("Needs approval", "Yes" if res.get("needs_approval") else "No", "big")

if pending:
    st.warning("**Your approval is needed for this request.**")
    a1, a2, _ = st.columns([2, 2, 3])
    # Uses the ticket that was triaged, even if the text box was edited afterwards
    if a1.button("✅ Approve", type="primary", width="stretch", disabled=not api_online):
        run_triage(st.session_state.result_ticket, True)
    if a2.button("✖ Reject", width="stretch", disabled=not api_online):
        run_triage(st.session_state.result_ticket, False)

tab1, tab2 = st.tabs(["💬 Reply", "📋 Context and policy"])

with tab1:
    if reply:
        st.code(reply, language=None, wrap_lines=True)
        st.download_button("Download reply", reply, file_name="reply.txt")
    else:
        st.info("No reply yet." + (" Approve or rejectfirst." if pending else ""))

with tab2:
    left, right = st.columns(2)
    with left:
        card("Database record", res.get("db_info") or "N/A")
    with right:
        card("Matched policy", res.get("rag_policy") or "N/A")
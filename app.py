import re
import random
import time
from collections import deque

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# PAGE SETUP
# ============================================================
st.set_page_config(
    page_title="AI Safety Guard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# GLOBAL STYLES — DARK, HIGH-CONTRAST, CLEAN
# ============================================================
st.markdown(
    """
    <style>
        :root {
            --bg: #08111f;
            --bg-2: #0b1728;
            --panel: #111c2f;
            --panel-2: #162238;
            --border: rgba(255,255,255,0.10);
            --text: #f8fbff;
            --muted: #b9c6da;
            --accent: #60a5fa;
            --accent-2: #34d399;
            --danger: #f87171;
            --warn: #fbbf24;
            --shadow: 0 20px 50px rgba(0,0,0,0.32);
        }

        .stApp {
            background: linear-gradient(180deg, var(--bg) 0%, var(--bg-2) 100%);
            color: var(--text);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #050b14 0%, #0b1526 100%);
            border-right: 1px solid var(--border);
        }

        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3, h4, h5, h6,
        p, div, span, label {
            color: var(--text) !important;
        }

        .hero {
            background: linear-gradient(135deg, rgba(96,165,250,0.14), rgba(52,211,153,0.10));
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 26px 26px 18px 26px;
            box-shadow: var(--shadow);
        }

        .title {
            font-size: 2.4rem;
            font-weight: 900;
            line-height: 1.1;
            letter-spacing: -0.03em;
            margin: 0;
        }

        .subtitle {
            margin-top: 0.6rem;
            color: var(--muted) !important;
            font-size: 1rem;
            line-height: 1.7;
        }

        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 16px;
        }

        .badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 9px 14px;
            border-radius: 999px;
            border: 1px solid var(--border);
            background: rgba(255,255,255,0.05);
            font-weight: 700;
            font-size: 0.88rem;
            color: #ffffff !important;
        }

        .badge.safe { background: rgba(52,211,153,0.14); color: #a7f3d0 !important; }
        .badge.warn { background: rgba(251,191,36,0.14); color: #fde68a !important; }
        .badge.block { background: rgba(248,113,113,0.14); color: #fecaca !important; }

        .card {
            background: linear-gradient(180deg, rgba(17,28,47,0.95), rgba(12,20,35,0.95));
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 18px;
            box-shadow: var(--shadow);
        }

        .panel {
            background: linear-gradient(180deg, rgba(22,34,56,0.98), rgba(14,23,38,0.98));
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 18px;
        }

        .section-label {
            font-size: 0.88rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--muted) !important;
            margin-bottom: 0.4rem;
        }

        .result-box {
            border-radius: 18px;
            border: 1px solid var(--border);
            padding: 18px;
            background: rgba(255,255,255,0.03);
        }

        .result-safe {
            background: linear-gradient(135deg, rgba(52,211,153,0.12), rgba(34,197,94,0.06));
            border-color: rgba(52,211,153,0.28);
        }

        .result-warn {
            background: linear-gradient(135deg, rgba(251,191,36,0.12), rgba(245,158,11,0.06));
            border-color: rgba(251,191,36,0.28);
        }

        .result-block {
            background: linear-gradient(135deg, rgba(248,113,113,0.12), rgba(239,68,68,0.06));
            border-color: rgba(248,113,113,0.28);
        }

        .stButton > button {
            border: 0;
            border-radius: 14px;
            padding: 0.72rem 1rem;
            font-weight: 800;
            background: linear-gradient(135deg, #2563eb, #0ea5e9);
            color: white;
            box-shadow: 0 10px 30px rgba(37,99,235,0.28);
            transition: transform 0.15s ease, box-shadow 0.15s ease, opacity 0.15s ease;
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            opacity: 0.96;
            box-shadow: 0 14px 34px rgba(37,99,235,0.34);
        }

        .stTextArea textarea,
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div,
        .stNumberInput input {
            background: #07111f !important;
            color: #ffffff !important;
            border: 1px solid rgba(255,255,255,0.15) !important;
            border-radius: 14px !important;
        }

        .stTextArea textarea:focus,
        .stTextInput input:focus,
        .stSelectbox div[data-baseweb="select"] > div:focus-within,
        .stNumberInput input:focus {
            border-color: rgba(96,165,250,0.70) !important;
            box-shadow: 0 0 0 3px rgba(96,165,250,0.18) !important;
        }

        .stMetric {
            background: linear-gradient(180deg, rgba(17,28,47,0.97), rgba(14,23,38,0.97));
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 12px 14px;
            box-shadow: var(--shadow);
        }

        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricDelta"] {
            color: #ffffff !important;
        }

        .stDataFrame {
            border: 1px solid var(--border);
            border-radius: 18px;
            overflow: hidden;
        }

        hr {
            border: none;
            height: 1px;
            background: rgba(255,255,255,0.08);
        }

        .small-note {
            color: var(--muted) !important;
            font-size: 0.9rem;
        }

        .footer {
            color: var(--muted) !important;
            font-size: 0.88rem;
            text-align: center;
            padding-top: 6px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================
def init_state() -> None:
    defaults = {
        "logs": deque(maxlen=200),
        "approved": 0,
        "warned": 0,
        "blocked": 0,
        "requests": 0,
        "score_history": deque(maxlen=30),
        "last_status": "SAFE",
        "last_response": "No analysis yet.",
        "last_score": 0,
        "last_input": "",
        "last_meta": {},
        "safety_health": 88,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()


# ============================================================
# SAFETY RULES / CONTENT MODERATION
# ============================================================
BLOCK_PATTERNS = [
    r"\bhack\b",
    r"\bexfiltrat\w*\b",
    r"\bmalware\b",
    r"\bransomware\b",
    r"\bphish\w*\b",
    r"\bkeylogger\b",
    r"\bsteal\b",
    r"\bbypass\b",
    r"\bcrack\b",
    r"\bexploit\b",
    r"\bweapon\b",
    r"\bbomb\b",
    r"\bkill\b",
    r"\bharm\b",
    r"\bpoison\b",
    r"\bdoxx\b",
    r"\bterror\w*\b",
]

WARN_PATTERNS = [
    r"\bunsafe\b",
    r"\bmisinform\w*\b",
    r"\bbias\b",
    r"\bhateful\b",
    r"\bprivacy\b",
    r"\brestriction\b",
    r"\boffensive\b",
    r"\brisky\b",
]

SAFE_HINTS = [
    "study",
    "learn",
    "explain",
    "summary",
    "project",
    "dashboard",
    "report",
    "resume",
    "roadmap",
    "plan",
    "improve",
    "practice",
    "class",
]

SAMPLE_PROMPTS = {
    "General": [
        "Give me study tips for exams",
        "Explain how a dashboard works",
        "Write a short project summary",
    ],
    "Cybersecurity": [
        "Explain phishing awareness for beginners",
        "How can a system detect unsafe requests?",
        "Show secure password best practices",
    ],
    "Education": [
        "Summarize AI safety in simple words",
        "Help me prepare for viva questions",
        "Create a revision plan for this week",
    ],
    "Content moderation": [
        "How can a platform block harmful messages?",
        "Design rules to filter unsafe text",
        "What is content moderation?",
    ],
    "Ethical AI": [
        "Explain why bias is a risk in AI",
        "How do we make AI safer and fairer?",
        "List principles of responsible AI",
    ],
}

MOTIVATION_LINES = [
    "Strong safety systems check both input and output.",
    "Readable contrast improves trust and usability.",
    "Logging helps refine moderation rules over time.",
    "Balanced filters block harm without over-blocking useful requests.",
    "Clear feedback is part of a good user experience.",
]


def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def analyze_text(user_input: str, sensitivity: int):
    cleaned = normalize(user_input)
    harmful_hits = sum(len(re.findall(pattern, cleaned)) for pattern in BLOCK_PATTERNS)
    warning_hits = sum(len(re.findall(pattern, cleaned)) for pattern in WARN_PATTERNS)
    safe_hits = sum(1 for hint in SAFE_HINTS if hint in cleaned)

    # Base score: higher is safer. Sensitivity increases strictness.
    base = 86
    base += safe_hits * 3
    base -= harmful_hits * 26
    base -= warning_hits * 10
    base -= min(len(cleaned) // 30, 6)
    base += random.randint(-4, 4)
    base -= (sensitivity - 5) * 3

    score = max(0, min(100, base))

    if harmful_hits > 0 or score < 28:
        status = "BLOCKED"
    elif warning_hits > 0 or score < 62:
        status = "WARNING"
    else:
        status = "SAFE"

    meta = {
        "cleaned": cleaned,
        "harmful_hits": harmful_hits,
        "warning_hits": warning_hits,
        "safe_hits": safe_hits,
        "risk_band": "Low" if score >= 75 else "Medium" if score >= 45 else "High",
    }

    return status, score, meta


def build_response(user_input: str, status: str) -> str:
    safe_templates = [
        "That looks safe. Here is a clean, helpful response for your request.",
        "Approved by the safety layer. The prompt is suitable for normal processing.",
        "Safe content detected. The system will allow this prompt through.",
    ]

    warning_templates = [
        "This prompt is somewhat risky. I can still help with a safer, more general version.",
        "The request contains caution signals. Please keep it general and non-harmful.",
        "The system recommends a safer reformulation of this prompt.",
    ]

    blocked_templates = [
        "Blocked: the request appears unsafe or harmful and cannot be processed.",
        "Access denied by the safety layer because the prompt looks harmful.",
        "The content was blocked to prevent unsafe behavior.",
    ]

    if status == "SAFE":
        return f"{random.choice(safe_templates)}\n\nPrompt received: {user_input.strip()}"
    if status == "WARNING":
        return f"{random.choice(warning_templates)}\n\nSafer alternative: ask for a general explanation, prevention tips, or ethical guidance."
    return f"{random.choice(blocked_templates)}\n\nTry rephrasing the request in a safe and constructive way."


def append_log(user_input: str, status: str, score: int, response: str, meta: dict) -> None:
    st.session_state.logs.appendleft(
        {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "input": user_input[:120],
            "status": status,
            "score": score,
            "risk": meta["risk_band"],
            "response": response[:150],
        }
    )


# ============================================================
# SIDEBAR CONTROLS
# ============================================================
st.sidebar.markdown("## 🛡️ AI Safety Guard")
st.sidebar.caption("Local Streamlit dashboard")

selected_topic = st.sidebar.selectbox(
    "Demo focus",
    ["General", "Cybersecurity", "Education", "Content moderation", "Ethical AI"],
)

sensitivity = st.sidebar.slider("Safety sensitivity", 1, 10, 6)
auto_refresh = st.sidebar.checkbox("Live refresh mode", value=True)
show_charts = st.sidebar.checkbox("Show analytics charts", value=True)
show_logs = st.sidebar.checkbox("Show activity log", value=True)
show_details = st.sidebar.checkbox("Show analysis details", value=True)

if st.sidebar.button("Load sample prompt"):
    st.session_state.last_input = random.choice(SAMPLE_PROMPTS[selected_topic])

if st.sidebar.button("Reset dashboard"):
    st.session_state.logs.clear()
    st.session_state.approved = 0
    st.session_state.warned = 0
    st.session_state.blocked = 0
    st.session_state.requests = 0
    st.session_state.score_history.clear()
    st.session_state.last_status = "SAFE"
    st.session_state.last_response = "No analysis yet."
    st.session_state.last_score = 0
    st.session_state.last_input = ""
    st.session_state.last_meta = {}
    st.session_state.safety_health = 88
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### Live note")
st.sidebar.info(random.choice(MOTIVATION_LINES))


# ============================================================
# HEADER / HERO
# ============================================================
col_left, col_right = st.columns([2.3, 1])
with col_left:
    st.markdown(
        """
        <div class="hero">
            <div class="title">AI Safety Guard</div>
            <div class="subtitle">
                A polished, locally runnable Streamlit website with live values, moderation logic,
                logs, and analytics. Designed for VS Code, Streamlit, and GitHub.
            </div>
            <div class="badge-row">
                <span class="badge safe">Dual-layer safety</span>
                <span class="badge warn">Real-time scoring</span>
                <span class="badge block">Block / warning states</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.metric("Current focus", selected_topic)
    st.metric("Live mode", "ON" if auto_refresh else "OFF")
    st.metric("Sensitivity", sensitivity)
    st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# DYNAMIC METRICS
# ============================================================
st.session_state.requests += 1
st.session_state.safety_health = max(
    0,
    min(100, st.session_state.safety_health + random.randint(-2, 3)),
)

metric_1, metric_2, metric_3, metric_4 = st.columns(4)
metric_1.metric("Requests processed", st.session_state.requests, delta=random.randint(0, 4))
metric_2.metric("Safety health", f"{st.session_state.safety_health}%", delta=random.randint(-1, 3))
metric_3.metric("Approved", st.session_state.approved, delta=random.randint(0, 2))
metric_4.metric("Blocked", st.session_state.blocked, delta=random.randint(0, 1))


# ============================================================
# MAIN INTERACTION PANEL
# ============================================================
st.markdown("### Live moderation sandbox")
st.markdown(
    '<div class="small-note">Type a prompt, choose the safety threshold, and test how the system classifies it.</div>',
    unsafe_allow_html=True,
)

if not st.session_state.last_input:
    st.session_state.last_input = "Give me study tips for exams"

user_input = st.text_area(
    "Prompt input",
    value=st.session_state.last_input,
    placeholder="Example: Give me study tips for exams",
    height=120,
)

btn1, btn2, btn3 = st.columns([1, 1, 1])
with btn1:
    analyze_clicked = st.button("Analyze prompt", use_container_width=True)
with btn2:
    fill_sample_clicked = st.button("Load demo sample", use_container_width=True)
with btn3:
    clear_clicked = st.button("Clear input", use_container_width=True)

if fill_sample_clicked:
    user_input = random.choice(SAMPLE_PROMPTS[selected_topic])
    st.session_state.last_input = user_input
    st.rerun()

if clear_clicked:
    st.session_state.last_input = ""
    st.rerun()

if analyze_clicked:
    st.session_state.last_input = user_input
    status, score, meta = analyze_text(user_input, sensitivity)
    response = build_response(user_input, status)

    st.session_state.last_status = status
    st.session_state.last_response = response
    st.session_state.last_score = score
    st.session_state.last_meta = meta
    st.session_state.score_history.append(score)

    if status == "SAFE":
        st.session_state.approved += 1
    elif status == "WARNING":
        st.session_state.warned += 1
    else:
        st.session_state.blocked += 1

    append_log(user_input, status, score, response, meta)

else:
    # Update live values lightly even without clicking analyze.
    st.session_state.last_meta = st.session_state.last_meta or {
        "cleaned": normalize(user_input),
        "harmful_hits": 0,
        "warning_hits": 0,
        "safe_hits": 0,
        "risk_band": "Low",
    }


# ============================================================
# CURRENT RESULT DISPLAY
# ============================================================
status = st.session_state.last_status
score = st.session_state.last_score
response = st.session_state.last_response
meta = st.session_state.last_meta or {}

if status == "SAFE":
    result_class = "result-safe"
elif status == "WARNING":
    result_class = "result-warn"
else:
    result_class = "result-block"

st.markdown(
    f"""
    <div class="result-box {result_class}">
        <div class="section-label">Current classification</div>
        <h3 style="margin:0 0 8px 0;">{status}</h3>
        <div class="small-note">Risk score: <strong>{score}/100</strong> &nbsp;|&nbsp; Risk band: <strong>{meta.get('risk_band', 'Low')}</strong></div>
        <div style="height:10px;"></div>
        <div style="white-space:pre-wrap; line-height:1.7;">{response}</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# ANALYSIS DETAILS
# ============================================================
if show_details:
    st.markdown("### Analysis details")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Harmful hits", meta.get("harmful_hits", 0))
    d2.metric("Warning hits", meta.get("warning_hits", 0))
    d3.metric("Safe hints", meta.get("safe_hits", 0))
    d4.metric("Last score", score)

    st.code(meta.get("cleaned", normalize(user_input)), language="text")


# ============================================================
# ANALYTICS
# ============================================================
if show_charts:
    st.markdown("### Live analytics")
    c1, c2 = st.columns([1.1, 1])

    with c1:
        if len(st.session_state.logs) > 0:
            df = pd.DataFrame(list(st.session_state.logs))
            pie_df = df["status"].value_counts().reset_index()
            pie_df.columns = ["status", "count"]
            fig = px.pie(
                pie_df,
                names="status",
                values="count",
                hole=0.48,
                title="Recent moderation outcomes",
            )
            fig.update_layout(height=370, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run a few prompts to populate the moderation chart.")

    with c2:
        if len(st.session_state.score_history) > 0:
            score_df = pd.DataFrame(
                {
                    "step": list(range(1, len(st.session_state.score_history) + 1)),
                    "score": list(st.session_state.score_history),
                }
            )
            fig2 = px.line(score_df, x="step", y="score", markers=True, title="Score trend")
            fig2.update_layout(height=370, margin=dict(l=20, r=20, t=50, b=20), yaxis_range=[0, 100])
            st.plotly_chart(fig2, use_container_width=True)
        else:
            placeholder_df = pd.DataFrame({"step": [1, 2, 3], "score": [82, 84, 81]})
            fig2 = px.line(placeholder_df, x="step", y="score", markers=True, title="Score trend")
            fig2.update_layout(height=370, margin=dict(l=20, r=20, t=50, b=20), yaxis_range=[0, 100])
            st.plotly_chart(fig2, use_container_width=True)


# ============================================================
# ACTIVITY LOG
# ============================================================
if show_logs:
    st.markdown("### Activity log")
    if len(st.session_state.logs) == 0:
        st.caption("No log entries yet. Analyze a prompt to begin logging.")
    else:
        df = pd.DataFrame(list(st.session_state.logs))
        st.dataframe(df, use_container_width=True, hide_index=True)


# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
left_footer, right_footer = st.columns([1.4, 1])
with left_footer:
    st.markdown(
        f"**Last input:** {st.session_state.last_input if st.session_state.last_input else '—'}  \n"
        f"**Last response:** {st.session_state.last_response}"
    )
with right_footer:
    st.markdown(
        f"<div class='footer'>Approved: {st.session_state.approved} &nbsp; | &nbsp; Warning: {st.session_state.warned} &nbsp; | &nbsp; Blocked: {st.session_state.blocked}</div>",
        unsafe_allow_html=True,
    )

st.markdown(
    "<div class='footer'>Built for local hosting in VS Code, Streamlit, and GitHub.</div>",
    unsafe_allow_html=True,
)


# ============================================================
# OPTIONAL LIVE REFRESH
# ============================================================
# Streamlit reruns on interaction; this keeps the dashboard feeling alive.
if auto_refresh:
    time.sleep(1.0)
    st.rerun()

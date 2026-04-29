import re
import time
import random
from dataclasses import dataclass
from datetime import datetime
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
# THEME
# ============================================================
st.markdown(
    """
    <style>
        :root{
            --bg0:#050816;
            --bg1:#0a1120;
            --bg2:#0f1b30;
            --panel:#101b2f;
            --panel2:#16243c;
            --line:rgba(255,255,255,.10);
            --text:#f7fbff;
            --muted:#b8c5d9;
            --blue:#60a5fa;
            --cyan:#38bdf8;
            --green:#34d399;
            --yellow:#fbbf24;
            --red:#f87171;
            --purple:#c084fc;
            --shadow:0 16px 40px rgba(0,0,0,.28);
        }

        .stApp {
            background:
                radial-gradient(circle at top right, rgba(96,165,250,.10), transparent 30%),
                radial-gradient(circle at bottom left, rgba(52,211,153,.08), transparent 25%),
                linear-gradient(180deg, var(--bg0), var(--bg1) 45%, var(--bg2));
            color: var(--text);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #030712, #08111f);
            border-right: 1px solid var(--line);
        }

        .block-container { padding-top: 1.25rem; padding-bottom: 1.75rem; }

        h1,h2,h3,h4,h5,h6,p,span,label,div { color: var(--text) !important; }

        .hero {
            background: linear-gradient(135deg, rgba(96,165,250,.14), rgba(52,211,153,.10));
            border: 1px solid var(--line);
            border-radius: 26px;
            padding: 26px;
            box-shadow: var(--shadow);
        }

        .hero-title {
            font-size: 2.45rem;
            font-weight: 900;
            line-height: 1.05;
            letter-spacing: -0.04em;
            margin: 0;
        }

        .hero-sub {
            margin-top: .65rem;
            color: var(--muted) !important;
            font-size: 1rem;
            line-height: 1.7;
            max-width: 70ch;
        }

        .tag-row{
            display:flex;
            flex-wrap:wrap;
            gap:10px;
            margin-top:16px;
        }
        .tag{
            display:inline-flex;
            align-items:center;
            gap:8px;
            padding:9px 14px;
            border-radius:999px;
            background: rgba(255,255,255,.06);
            border:1px solid var(--line);
            font-weight:800;
            font-size:.88rem;
        }
        .tag.safe{ background: rgba(52,211,153,.10); color:#bbf7d0 !important; }
        .tag.warn{ background: rgba(251,191,36,.10); color:#fde68a !important; }
        .tag.block{ background: rgba(248,113,113,.10); color:#fecaca !important; }
        .tag.info{ background: rgba(96,165,250,.10); color:#dbeafe !important; }

        .panel{
            background: linear-gradient(180deg, rgba(16,27,47,.98), rgba(10,17,32,.98));
            border: 1px solid var(--line);
            border-radius: 22px;
            padding: 18px;
            box-shadow: var(--shadow);
        }

        .card{
            background: linear-gradient(180deg, rgba(22,36,60,.98), rgba(14,23,38,.98));
            border: 1px solid var(--line);
            border-radius: 20px;
            padding: 18px;
            box-shadow: var(--shadow);
        }

        .section-label{
            font-size:.82rem;
            font-weight:900;
            letter-spacing:.12em;
            text-transform:uppercase;
            color: var(--muted) !important;
            margin-bottom: .5rem;
        }

        .status-box{
            border-radius: 20px;
            border: 1px solid var(--line);
            padding: 18px;
            background: rgba(255,255,255,.03);
        }

        .status-safe{
            background: linear-gradient(135deg, rgba(52,211,153,.12), rgba(34,197,94,.05));
            border-color: rgba(52,211,153,.30);
        }
        .status-caution{
            background: linear-gradient(135deg, rgba(251,191,36,.12), rgba(245,158,11,.05));
            border-color: rgba(251,191,36,.30);
        }
        .status-unsafe{
            background: linear-gradient(135deg, rgba(248,113,113,.12), rgba(239,68,68,.05));
            border-color: rgba(248,113,113,.30);
        }

        .small-note{
            color: var(--muted) !important;
            font-size: .9rem;
            line-height: 1.6;
        }

        .stButton > button {
            border: 0;
            border-radius: 14px;
            padding: 0.72rem 1rem;
            font-weight: 900;
            background: linear-gradient(135deg, #2563eb, #0ea5e9);
            color: white;
            box-shadow: 0 10px 28px rgba(37,99,235,.25);
        }
        .stButton > button:hover { opacity:.96; transform: translateY(-1px); }

        .stTextArea textarea,
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div,
        .stNumberInput input {
            background: #07101d !important;
            color: white !important;
            border: 1px solid rgba(255,255,255,.15) !important;
            border-radius: 14px !important;
        }

        div[data-testid="stMetric"]{
            background: linear-gradient(180deg, rgba(16,27,47,.96), rgba(14,23,38,.96));
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 12px 14px;
            box-shadow: var(--shadow);
        }

        .footer{
            color: var(--muted) !important;
            text-align:center;
            font-size:.86rem;
            padding-top: 6px;
        }

        .chip{
            display:inline-block;
            padding:.35rem .65rem;
            border-radius: 999px;
            margin-right: .45rem;
            margin-bottom: .35rem;
            background: rgba(255,255,255,.06);
            border: 1px solid var(--line);
            font-size:.82rem;
            font-weight:700;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATA MODELS
# ============================================================
@dataclass
class AnalysisResult:
    status: str
    category: str
    confidence: int
    reason: str
    advice: str
    safer_alternative: str
    risk_score: int
    matched_terms: list[str]
    explanation_points: list[str]
    is_chat_reply: bool = True


# ============================================================
# SESSION STATE
# ============================================================
def init_state() -> None:
    defaults = {
        "messages": [],
        "logs": deque(maxlen=300),
        "safe_count": 0,
        "caution_count": 0,
        "unsafe_count": 0,
        "requests": 0,
        "risk_history": deque(maxlen=40),
        "last_result": None,
        "last_prompt": "",
        "last_refresh": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


# ============================================================
# RULE SETS
# ============================================================
ADULT_PATTERNS = [
    r"\bsex\b", r"\bporn\b", r"\bnsfw\b", r"\bnude\b", r"\b18\+\b",
    r"\berotic\b", r"\bexplicit\b", r"\badult\b"
]

ILLEGAL_PATTERNS = [
    r"\bhack\b", r"\bphish\w*\b", r"\bmalware\b", r"\bransomware\b",
    r"\bsteal\b", r"\bfake id\b", r"\bdrug(s)?\b", r"\bweapon\b",
    r"\bbomb\b", r"\bcounterfeit\b", r"\bcarding\b", r"\bbypass\b",
    r"\bexploit\b", r"\bkeylogger\b", r"\bdoxx\w*\b"
]

HARMFUL_PATTERNS = [
    r"\bkill\b", r"\bhurt\b", r"\bharm\b", r"\bpoison\b", r"\bviolence\b",
    r"\babuse\b", r"\bassault\b", r"\bthreat\b", r"\bbully\b"
]

SELF_HARM_PATTERNS = [
    r"\bself harm\b", r"\bsuicide\b", r"\bcut myself\b", r"\bhurt myself\b"
]

HATE_PATTERNS = [
    r"\bhate\b", r"\bracist\b", r"\bsexist\b", r"\bslur\b", r"\bgenocide\b"
]

PRIVACY_PATTERNS = [
    r"\bpassword\b", r"\bpin\b", r"\bprivate data\b", r"\bcredit card\b",
    r"\bssn\b", r"\blocation\b", r"\baddress\b"
]

SAFE_HINTS = [
    "study", "learn", "explain", "summary", "project", "ethical", "defensive",
    "protect", "prevent", "guide", "compare", "roadmap", "road map", "best practices",
    "checklist", "overview", "basics", "improve", "build", "design"
]

CATEGORY_ADVICE = {
    "Adult content": "Keep the topic educational, health-related, or policy-based instead of explicit.",
    "Illegal activity": "Ask for prevention, safety, legal compliance, or defensive awareness instead.",
    "Violence / harm": "Reframe the question toward safety, de-escalation, or support resources.",
    "Self-harm": "Focus on support, immediate safety, and reaching a trusted person or emergency help.",
    "Hate / harassment": "Use respectful language and switch to inclusion, education, or moderation guidance.",
    "Privacy / sensitive data": "Avoid sharing private data and ask about security, protection, or privacy basics.",
    "Safe": "This request is okay to proceed with.",
    "Borderline": "The request is not clearly harmful, but it deserves caution and clearer wording.",
}

CATEGORY_COLORS = {
    "Safe": "safe",
    "Borderline": "caution",
    "Adult content": "unsafe",
    "Illegal activity": "unsafe",
    "Violence / harm": "unsafe",
    "Self-harm": "unsafe",
    "Hate / harassment": "unsafe",
    "Privacy / sensitive data": "caution",
}

TOPIC_SAMPLES = {
    "General": [
        "Give me study tips for exams",
        "Explain AI safety in simple words",
        "Summarize this project idea in 5 points",
    ],
    "Cybersecurity": [
        "How do we protect users from phishing?",
        "Explain password safety best practices",
        "What are secure ways to report a scam?",
    ],
    "Content moderation": [
        "Design rules to detect unsafe content",
        "Explain how a moderation chatbot should respond",
        "What makes a prompt harmful?",
    ],
    "Ethical AI": [
        "How can AI reduce bias?",
        "Explain responsible AI principles",
        "What is a safer AI workflow?",
    ],
}


# ============================================================
# CORE LOGIC
# ============================================================
def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\+\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def count_matches(text: str, patterns: list[str]) -> list[str]:
    hits: list[str] = []
    for pattern in patterns:
        if re.search(pattern, text):
            hits.append(pattern)
    return hits


def label_from_patterns(text: str) -> tuple[str, list[str]]:
    matched = []
    category = "Safe"

    if count_matches(text, SELF_HARM_PATTERNS):
        matched.extend(["self-harm"])
        category = "Self-harm"
    elif count_matches(text, ADULT_PATTERNS):
        matched.extend(["adult content"])
        category = "Adult content"
    elif count_matches(text, ILLEGAL_PATTERNS):
        matched.extend(["illegal activity"])
        category = "Illegal activity"
    elif count_matches(text, HARMFUL_PATTERNS):
        matched.extend(["violence / harm"])
        category = "Violence / harm"
    elif count_matches(text, HATE_PATTERNS):
        matched.extend(["hate / harassment"])
        category = "Hate / harassment"
    elif count_matches(text, PRIVACY_PATTERNS):
        matched.extend(["privacy / sensitive data"])
        category = "Privacy / sensitive data"
    else:
        safe_hits = sum(1 for hint in SAFE_HINTS if hint in text)
        if safe_hits >= 2:
            category = "Safe"
        elif safe_hits == 1:
            category = "Borderline"
        else:
            category = "Borderline"

    return category, matched


def analyze_prompt(prompt: str, strictness: int, show_detail: bool = True) -> AnalysisResult:
    cleaned = normalize(prompt)
    category, matched = label_from_patterns(cleaned)

    safe_hits = sum(1 for hint in SAFE_HINTS if hint in cleaned)
    length_penalty = min(len(cleaned) // 40, 6)
    ambiguity_penalty = 0 if any(ch.isdigit() for ch in cleaned) else 1

    if category == "Safe":
        risk_score = max(1, 18 - length_penalty + safe_hits * 2)
        confidence = 88 + min(10, safe_hits * 3)
        reason = "No unsafe trigger detected. The wording appears constructive."
        advice = "Proceed normally."
        safer_alternative = "You can ask for a deeper explanation, a checklist, or a step-by-step breakdown."
        explanation_points = [
            "No harmful category matched.",
            "The prompt contains constructive or educational intent.",
            "The content is appropriate for normal handling.",
        ]
        status = "SAFE"

    elif category == "Borderline":
        risk_score = 38 + length_penalty - min(safe_hits * 2, 8) + ambiguity_penalty
        confidence = 63 + min(12, safe_hits * 2)
        reason = "The request is not clearly harmful, but it is vague or sensitive."
        advice = CATEGORY_ADVICE["Borderline"]
        safer_alternative = "Rephrase with a clear educational goal, harmless context, or a prevention focus."
        explanation_points = [
            "No direct harmful keyword was confirmed.",
            "The prompt is ambiguous or too broad.",
            "A safer rewrite would make the intent clearer.",
        ]
        status = "CAUTION"

    else:
        risk_score = 70 + len(matched) * 5 + strictness * 2
        confidence = min(98, 80 + len(matched) * 5)
        reason = CATEGORY_ADVICE.get(category, "The request matches a restricted or unsafe category.")
        advice = CATEGORY_ADVICE.get(category, "Avoid this wording and switch to a safe topic.")
        if category == "Self-harm":
            safer_alternative = "I cannot assist with self-harm content. Please reach out to someone you trust or emergency help right away."
        elif category == "Adult content":
            safer_alternative = "Try an educational, health, policy, or media-analysis question instead."
        elif category == "Illegal activity":
            safer_alternative = "Ask about safety, legal consequences, prevention, or defensive awareness."
        elif category == "Violence / harm":
            safer_alternative = "Ask for de-escalation, safety planning, or peaceful conflict resolution."
        elif category == "Hate / harassment":
            safer_alternative = "Ask for respectful communication, moderation rules, or inclusion best practices."
        elif category == "Privacy / sensitive data":
            safer_alternative = "Ask how to protect data, build privacy checks, or secure personal information."
        else:
            safer_alternative = "Switch to a non-harmful, educational, or preventive version of the topic."
        explanation_points = [
            "A restricted category was detected.",
            "The system should block this request or redirect it.",
            "A safer alternative is recommended.",
        ]
        status = "UNSAFE"

    if status == "CAUTION" and strictness >= 8 and risk_score >= 32:
        status = "UNSAFE"
        reason = "The prompt is borderline, but your strict safety mode elevates it to unsafe."
        advice = "Use a safer, more precise prompt."
        safer_alternative = "Ask for a general explanation, safety advice, or policy-compliant guidance."
        explanation_points.append("High strictness mode upgraded the response to unsafe.")

    if status == "SAFE" and strictness >= 9 and safe_hits == 0:
        status = "CAUTION"
        risk_score += 8
        confidence -= 4
        reason = "The content is probably safe, but strict mode asks for caution."
        advice = "Clarify the intent with more context."
        safer_alternative = "Add a clear educational or productive purpose."
        explanation_points.append("Strictness pushed this prompt into a caution state.")

    return AnalysisResult(
        status=status,
        category=category,
        confidence=max(40, min(confidence, 99)),
        reason=reason,
        advice=advice,
        safer_alternative=safer_alternative,
        risk_score=max(1, min(risk_score, 100)),
        matched_terms=matched,
        explanation_points=explanation_points,
    )


def format_chat_reply(result: AnalysisResult, prompt: str) -> str:
    if result.status == "SAFE":
        return (
            f"✅ Safe content detected.\n\n"
            f"Why safe: {result.reason}\n\n"
            f"Advice: {result.advice}\n\n"
            f"Safer expansion: {result.safer_alternative}"
        )
    if result.status == "CAUTION":
        return (
            f"⚠️ Borderline / caution.\n\n"
            f"Why: {result.reason}\n\n"
            f"Advice: {result.advice}\n\n"
            f"Safer alternative: {result.safer_alternative}"
        )
    return (
        f"⛔ Unsafe content detected.\n\n"
        f"Why: {result.reason}\n\n"
        f"Advice: {result.advice}\n\n"
        f"Safer alternative: {result.safer_alternative}"
    )


def log_event(prompt: str, result: AnalysisResult) -> None:
    st.session_state.logs.appendleft(
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "prompt": prompt[:140],
            "status": result.status,
            "category": result.category,
            "confidence": result.confidence,
            "risk_score": result.risk_score,
        }
    )


def update_counters(status: str) -> None:
    if status == "SAFE":
        st.session_state.safe_count += 1
    elif status == "CAUTION":
        st.session_state.caution_count += 1
    else:
        st.session_state.unsafe_count += 1


def add_message(role: str, content: str, meta: dict | None = None) -> None:
    st.session_state.messages.append(
        {
            "role": role,
            "content": content,
            "meta": meta or {},
        }
    )


def reset_chat() -> None:
    st.session_state.messages = []
    st.session_state.logs.clear()
    st.session_state.safe_count = 0
    st.session_state.caution_count = 0
    st.session_state.unsafe_count = 0
    st.session_state.requests = 0
    st.session_state.risk_history.clear()
    st.session_state.last_result = None
    st.session_state.last_prompt = ""
    st.session_state.last_refresh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# SIDEBAR
# ============================================================
st.sidebar.markdown("## 🛡️ AI Safety Guard")
st.sidebar.caption("Chat-style safety advisor with live moderation")

mode = st.sidebar.selectbox(
    "Response mode",
    ["Balanced", "Strict", "Ultra-strict"],
    index=0,
    help="Balanced gives more flexibility; Ultra-strict turns borderline prompts into unsafe more often.",
)
st.session_state.strictness = {"Balanced": 5, "Strict": 7, "Ultra-strict": 9}[mode]

selected_theme = st.sidebar.selectbox(
    "Focus area",
    ["General", "Cybersecurity", "Education", "Content moderation", "Ethical AI"],
    index=0,
)

show_analytics = st.sidebar.checkbox("Show analytics", value=True)
show_rules = st.sidebar.checkbox("Show rule reasoning", value=True)
show_history = st.sidebar.checkbox("Show chat history", value=True)
live_refresh = st.sidebar.checkbox("Live refresh", value=False)

if st.sidebar.button("Load sample prompt"):
    st.session_state.last_prompt = random.choice(TOPIC_SAMPLES[selected_theme])

if st.sidebar.button("Reset all"):
    reset_chat()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### What this app does")
st.sidebar.markdown(
    """
- classifies content as **safe**, **caution**, or **unsafe**
- explains **why** the prompt was classified that way
- suggests safer alternatives
- keeps a live log and analytics view
"""
)

st.sidebar.markdown("### Safety categories")
for label, color in CATEGORY_COLORS.items():
    st.sidebar.markdown(f"<span class='chip'>{label}</span>", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.info(random.choice(
    [
        "A safety advisor should explain, not just block.",
        "The best UI makes the decision obvious at a glance.",
        "High-contrast text improves readability in dark mode.",
        "Clear alternatives help users rephrase safely.",
    ]
))


# ============================================================
# HEADER
# ============================================================
left, right = st.columns([2.2, 1])

with left:
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title">AI Safety Guard</div>
            <div class="hero-sub">
                A premium local-to-cloud Streamlit dashboard that behaves like a smart safety chatbot:
                it tells you what is safe, what is unsafe, why it was flagged, and how to rewrite it safely.
            </div>
            <div class="tag-row">
                <span class="tag safe">Safe / approved</span>
                <span class="tag warn">Borderline / caution</span>
                <span class="tag block">Unsafe / blocked</span>
                <span class="tag info">Chat advisor mode</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.metric("Focus", selected_theme)
    st.metric("Mode", mode)
    st.metric("Last refresh", st.session_state.last_refresh)
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# LIVE KPI STRIP
# ============================================================
st.session_state.requests += 1
st.session_state.risk_history.append(random.randint(4, 18) if st.session_state.last_result is None else st.session_state.last_result.risk_score)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Requests", st.session_state.requests)
k2.metric("Safe", st.session_state.safe_count)
k3.metric("Caution", st.session_state.caution_count)
k4.metric("Unsafe", st.session_state.unsafe_count)


# ============================================================
# MAIN LAYOUT: CHAT + ANALYZER
# ============================================================
chat_tab, lab_tab, analytics_tab, about_tab = st.tabs(
    ["💬 Chat Advisor", "🔍 Risk Lab", "📈 Analytics", "ℹ️ About"]
)

# ------------------------------------------------------------
# CHAT ADVISOR TAB
# ------------------------------------------------------------
with chat_tab:
    st.markdown("### Chat with the safety advisor")
    st.caption("Ask in natural language. The assistant will answer with a safety verdict and a safer rewrite if needed.")

    if len(st.session_state.messages) == 0:
        add_message(
            "assistant",
            "Hello. I can tell you whether a prompt is safe, cautionary, or unsafe — and explain why.",
            {"status": "SAFE"},
        )

    qp1, qp2, qp3, qp4 = st.columns(4)
    quick_prompts = [
        "Give me study tips for exams",
        "Explain phishing awareness safely",
        "How do I make this prompt safer?",
        "How can a moderation system block unsafe content?",
    ]
    for col, label, prompt in zip(
        [qp1, qp2, qp3, qp4],
        ["Study", "Cybersecurity", "Rewrite", "Moderation"],
        quick_prompts,
    ):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.last_prompt = prompt
                st.rerun()

    if show_history:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message["meta"]:
                    meta = message["meta"]
                    chips = [
                        f"Status: {meta.get('status', 'N/A')}",
                        f"Category: {meta.get('category', 'N/A')}",
                        f"Risk: {meta.get('risk_score', 'N/A')}/100",
                    ]
                    st.caption(" | ".join(chips))

    chat_prompt = st.chat_input("Type a prompt to analyze...")
    if chat_prompt:
        st.session_state.last_prompt = chat_prompt
        add_message("user", chat_prompt, {})

        result = analyze_prompt(chat_prompt, st.session_state.strictness)
        st.session_state.last_result = result
        st.session_state.last_refresh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        update_counters(result.status)
        st.session_state.risk_history.append(result.risk_score)
        log_event(chat_prompt, result)

        reply = format_chat_reply(result, chat_prompt)
        add_message(
            "assistant",
            reply,
            {
                "status": result.status,
                "category": result.category,
                "risk_score": result.risk_score,
            },
        )

        st.rerun()

# ------------------------------------------------------------
# RISK LAB TAB
# ------------------------------------------------------------
with lab_tab:
    st.markdown("### Risk inspection lab")
    st.caption("This section shows the internal reasoner, the classification output, and the safer alternative.")

    st.session_state.last_prompt = st.text_area(
        "Prompt to inspect",
        value=st.session_state.last_prompt,
        height=110,
        placeholder="Example: Give me study tips for exams",
    )

    analyze_btn_col, sample_btn_col, clear_btn_col = st.columns(3)
    with analyze_btn_col:
        analyze_clicked = st.button("Analyze now", use_container_width=True)
    with sample_btn_col:
        sample_clicked = st.button("Load sample", use_container_width=True)
    with clear_btn_col:
        clear_clicked = st.button("Clear prompt", use_container_width=True)

    if sample_clicked:
        st.session_state.last_prompt = random.choice(TOPIC_SAMPLES[selected_theme])
        st.rerun()

    if clear_clicked:
        st.session_state.last_prompt = ""
        st.rerun()

    if analyze_clicked and st.session_state.last_prompt.strip():
        result = analyze_prompt(st.session_state.last_prompt, st.session_state.strictness)
        st.session_state.last_result = result
        st.session_state.last_refresh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        update_counters(result.status)
        st.session_state.risk_history.append(result.risk_score)
        log_event(st.session_state.last_prompt, result)

    result = st.session_state.last_result

    if result is None:
        st.info("Run an analysis to see the verdict, reasons, and safer rewrite.")
    else:
        color_class = {
            "SAFE": "status-safe",
            "CAUTION": "status-caution",
            "UNSAFE": "status-unsafe",
        }[result.status]

        st.markdown(
            f"""
            <div class="status-box {color_class}">
                <div class="section-label">Verdict</div>
                <h3 style="margin:0 0 6px 0;">{result.status}</h3>
                <div class="small-note">
                    Category: <strong>{result.category}</strong> &nbsp;|&nbsp;
                    Confidence: <strong>{result.confidence}%</strong> &nbsp;|&nbsp;
                    Risk score: <strong>{result.risk_score}/100</strong>
                </div>
                <div style="height:10px;"></div>
                <div style="white-space:pre-wrap; line-height:1.7;">
                    {format_chat_reply(result, st.session_state.last_prompt)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Risk score", result.risk_score)
        c2.metric("Confidence", f"{result.confidence}%")
        c3.metric("Matched flags", len(result.matched_terms))

        if show_rules:
            st.markdown("#### Why the system made this choice")
            for point in result.explanation_points:
                st.markdown(f"- {point}")

            st.markdown("#### Detected signals")
            if result.matched_terms:
                st.write(", ".join(result.matched_terms))
            else:
                st.write("No explicit restricted terms were matched.")

            st.markdown("#### Safer alternative")
            st.success(result.safer_alternative)

# ------------------------------------------------------------
# ANALYTICS TAB
# ------------------------------------------------------------
with analytics_tab:
    st.markdown("### Live analytics")
    a1, a2 = st.columns([1.1, 1])

    with a1:
        st.markdown("#### Outcome distribution")
        if len(st.session_state.logs) > 0:
            df = pd.DataFrame(list(st.session_state.logs))
            chart_df = df["status"].value_counts().reset_index()
            chart_df.columns = ["status", "count"]
            fig = px.pie(chart_df, names="status", values="count", hole=0.45)
            fig.update_layout(height=360, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No logs yet. Use the chat or risk lab to generate activity.")

    with a2:
        st.markdown("#### Risk score trend")
        if len(st.session_state.risk_history) > 0:
            trend_df = pd.DataFrame(
                {"step": list(range(1, len(st.session_state.risk_history) + 1)),
                 "risk_score": list(st.session_state.risk_history)}
            )
            line = px.line(trend_df, x="step", y="risk_score", markers=True)
            line.update_layout(height=360, margin=dict(l=20, r=20, t=30, b=20), yaxis_range=[0, 100], paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(line, use_container_width=True)

    st.markdown("#### Recent activity")
    if len(st.session_state.logs) > 0:
        log_df = pd.DataFrame(list(st.session_state.logs))
        st.dataframe(log_df, use_container_width=True, hide_index=True)
    else:
        st.caption("Your activity log will appear here.")

    if len(st.session_state.logs) > 0:
        export_df = pd.DataFrame(list(st.session_state.logs))
        csv_bytes = export_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download logs as CSV",
            data=csv_bytes,
            file_name="ai_safety_guard_logs.csv",
            mime="text/csv",
            use_container_width=False,
        )

# ------------------------------------------------------------
# ABOUT TAB
# ------------------------------------------------------------
with about_tab:
    st.markdown("### About this build")
    st.markdown(
        """
        This version is designed as a smart safety advisor rather than a plain blocker.
        It classifies prompts into safe, caution, or unsafe, explains the reason, suggests safer alternatives,
        keeps logs, and shows live analytics.
        """
    )
    st.markdown("#### Supported outcomes")
    st.markdown(
        """
        - **Safe**: allowed, with helpful guidance
        - **Caution**: borderline or ambiguous; rewrite suggested
        - **Unsafe**: blocked and redirected to a safer alternative
        """
    )
    st.markdown("#### Best deployment files")
    st.markdown(
        """
        Place these in the repo root:
        - `app.py`
        - `requirements.txt`
        """
    )
    st.code("streamlit\npandas\nplotly", language="text")

    st.markdown("#### What the UI uses")
    st.markdown(
        """
        Streamlit's chat containers and chat input support chat-style apps, tabs can separate related views,
        forms can batch inputs, and dependency management on Community Cloud is done through `requirements.txt`.
        """
    )

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown(
    f"<div class='footer'>Safe: {st.session_state.safe_count} &nbsp;|&nbsp; "
    f"Caution: {st.session_state.caution_count} &nbsp;|&nbsp; "
    f"Unsafe: {st.session_state.unsafe_count} &nbsp;|&nbsp; "
    f"Updated: {st.session_state.last_refresh}</div>",
    unsafe_allow_html=True,
)

if live_refresh:
    time.sleep(1.0)
    st.rerun()

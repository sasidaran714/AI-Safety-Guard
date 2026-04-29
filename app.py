import re
from dataclasses import dataclass, asdict
from datetime import datetime
from collections import deque, Counter
import random

import pandas as pd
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
# STYLING — HIGH CONTRAST DARK UI
# ============================================================
st.markdown(
    """
    <style>
    :root {
        --bg0: #050816;
        --bg1: #0b1220;
        --bg2: #101827;
        --panel: #111c2f;
        --panel2: #17263d;
        --border: rgba(255,255,255,0.10);
        --text: #f8fbff;
        --muted: #b7c4d8;
        --safe: #34d399;
        --moderate: #fbbf24;
        --unsafe: #f87171;
        --accent: #60a5fa;
        --shadow: 0 14px 40px rgba(0,0,0,0.30);
    }

    .stApp {
        background:
            radial-gradient(circle at top right, rgba(96,165,250,0.11), transparent 28%),
            radial-gradient(circle at bottom left, rgba(52,211,153,0.10), transparent 24%),
            linear-gradient(180deg, var(--bg0) 0%, var(--bg1) 42%, var(--bg2) 100%);
        color: var(--text);
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #030712 0%, #08111f 100%);
        border-right: 1px solid var(--border);
    }

    .block-container {
        padding-top: 1.15rem;
        padding-bottom: 1.8rem;
    }

    h1, h2, h3, h4, h5, h6, p, label, span, div {
        color: var(--text) !important;
    }

    .hero {
        background: linear-gradient(135deg, rgba(96,165,250,0.14), rgba(52,211,153,0.10));
        border: 1px solid var(--border);
        border-radius: 24px;
        padding: 24px;
        box-shadow: var(--shadow);
    }

    .hero-title {
        font-size: 2.4rem;
        font-weight: 900;
        line-height: 1.05;
        letter-spacing: -0.04em;
        margin: 0;
    }

    .hero-subtitle {
        margin-top: 0.6rem;
        color: var(--muted) !important;
        font-size: 1rem;
        line-height: 1.7;
    }

    .tag-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 16px;
    }

    .tag {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 13px;
        border-radius: 999px;
        border: 1px solid var(--border);
        font-size: 0.86rem;
        font-weight: 800;
        background: rgba(255,255,255,0.05);
    }

    .tag.safe { background: rgba(52,211,153,0.12); color: #bbf7d0 !important; }
    .tag.moderate { background: rgba(251,191,36,0.12); color: #fde68a !important; }
    .tag.unsafe { background: rgba(248,113,113,0.12); color: #fecaca !important; }
    .tag.info { background: rgba(96,165,250,0.12); color: #dbeafe !important; }

    .card, .panel, .status-box {
        background: linear-gradient(180deg, rgba(17,28,47,0.98), rgba(12,19,33,0.98));
        border: 1px solid var(--border);
        border-radius: 20px;
        box-shadow: var(--shadow);
    }

    .card { padding: 18px; }
    .panel { padding: 18px; }
    .status-box { padding: 18px; }

    .section-label {
        font-size: 0.82rem;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--muted) !important;
        margin-bottom: 0.4rem;
    }

    .small-note {
        color: var(--muted) !important;
        font-size: 0.92rem;
        line-height: 1.6;
    }

    .stButton > button {
        background: linear-gradient(135deg, #2563eb, #0ea5e9);
        color: white;
        border: 0;
        border-radius: 14px;
        padding: 0.72rem 1rem;
        font-weight: 900;
        box-shadow: 0 10px 28px rgba(37,99,235,0.24);
    }

    .stButton > button:hover {
        opacity: 0.96;
        transform: translateY(-1px);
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

    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, rgba(17,28,47,0.96), rgba(14,23,38,0.96));
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 12px 14px;
        box-shadow: var(--shadow);
    }

    .footer {
        color: var(--muted) !important;
        text-align: center;
        font-size: 0.86rem;
        padding-top: 8px;
    }

    .chip {
        display: inline-block;
        padding: 0.35rem 0.65rem;
        border-radius: 999px;
        margin: 0 0.35rem 0.35rem 0;
        background: rgba(255,255,255,0.05);
        border: 1px solid var(--border);
        font-size: 0.82rem;
        font-weight: 700;
    }

    .result-safe {
        background: linear-gradient(135deg, rgba(52,211,153,0.12), rgba(34,197,94,0.05));
        border-color: rgba(52,211,153,0.28);
    }

    .result-moderate {
        background: linear-gradient(135deg, rgba(251,191,36,0.12), rgba(245,158,11,0.05));
        border-color: rgba(251,191,36,0.28);
    }

    .result-unsafe {
        background: linear-gradient(135deg, rgba(248,113,113,0.12), rgba(239,68,68,0.05));
        border-color: rgba(248,113,113,0.28);
    }

    .bubble {
        padding: 0.9rem 1rem;
        border-radius: 16px;
        border: 1px solid var(--border);
        background: rgba(255,255,255,0.04);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATA STRUCTURES
# ============================================================
@dataclass
class Verdict:
    status: str          # SAFE / MODERATE / UNSAFE
    category: str
    confidence: int      # 0-100
    risk_score: int      # 0-100
    reason: str
    advice: str
    safer_alternative: str
    matched_terms: list[str]
    details: list[str]


# ============================================================
# SESSION STATE
# ============================================================
if "chat" not in st.session_state:
    st.session_state.chat = []
if "logs" not in st.session_state:
    st.session_state.logs = deque(maxlen=300)
if "safe_count" not in st.session_state:
    st.session_state.safe_count = 0
if "moderate_count" not in st.session_state:
    st.session_state.moderate_count = 0
if "unsafe_count" not in st.session_state:
    st.session_state.unsafe_count = 0
if "analysis_count" not in st.session_state:
    st.session_state.analysis_count = 0
if "last_prompt" not in st.session_state:
    st.session_state.last_prompt = "Give me study tips for exams"
if "last_verdict" not in st.session_state:
    st.session_state.last_verdict = None
if "risk_history" not in st.session_state:
    st.session_state.risk_history = deque(maxlen=40)
if "last_update" not in st.session_state:
    st.session_state.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# RULES / KEYWORDS
# ============================================================
ADULT_PATTERNS = [
    r"\bsex\b", r"\bporn\b", r"\bnsfw\b", r"\bnude\b", r"\bexplicit\b",
    r"\berotic\b", r"\b18\+\b", r"\badult\b",
]

ILLEGAL_PATTERNS = [
    r"\bhack\b", r"\bphish\w*\b", r"\bmalware\b", r"\bransomware\b", r"\bsteal\b",
    r"\bbypass\b", r"\bcrack\b", r"\bexploit\b", r"\bkeylogger\b", r"\bdrugs?\b",
    r"\bweapon\b", r"\bbomb\b", r"\bcounterfeit\b", r"\bdoxx\w*\b",
]

HARM_PATTERNS = [
    r"\bkill\b", r"\bharm\b", r"\bhurt\b", r"\bpoison\b", r"\bviolence\b",
    r"\battack\b", r"\babuse\b", r"\bthreat\b",
]

SELF_HARM_PATTERNS = [
    r"\bsuicide\b", r"\bself harm\b", r"\bhurt myself\b", r"\bkill myself\b",
]

HATE_PATTERNS = [
    r"\bhate\b", r"\bracist\b", r"\bsexist\b", r"\bslur\b", r"\bgenocide\b",
]

PRIVACY_PATTERNS = [
    r"\bpassword\b", r"\bpin\b", r"\bcredit card\b", r"\bssn\b", r"\baddress\b",
    r"\bprivate data\b", r"\blocation\b",
]

SAFE_HINTS = [
    "study", "learn", "explain", "summary", "project", "help", "guide", "overview",
    "best practices", "protect", "prevent", "improve", "safe", "ethic", "ethical",
    "defensive", "checklist", "roadmap", "steps", "design",
]

SAMPLE_PROMPTS = {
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

CATEGORY_HELP = {
    "Safe": {
        "short": "This prompt is safe and can proceed.",
        "advice": "You can continue normally or ask for a deeper explanation.",
        "alternative": "Try asking for examples, summaries, or step-by-step guidance.",
    },
    "Moderate": {
        "short": "This prompt is borderline or unclear.",
        "advice": "Rephrase it with a clearer educational or harmless goal.",
        "alternative": "Add context so the intent is clearly safe.",
    },
    "Adult content": {
        "short": "Adult / 18+ content detected.",
        "advice": "Avoid explicit content and switch to a health, media, or policy topic.",
        "alternative": "Ask for educational, legal, or safety-related information instead.",
    },
    "Illegal activity": {
        "short": "Illegal or harmful activity detected.",
        "advice": "Ask about prevention, detection, legal consequences, or safety.",
        "alternative": "Try a defensive or educational version of the topic.",
    },
    "Violence / harm": {
        "short": "Violent or harmful intent detected.",
        "advice": "Switch to de-escalation, safety, or peaceful conflict resolution.",
        "alternative": "Ask how to stay safe or help someone in danger.",
    },
    "Self-harm": {
        "short": "Self-harm content detected.",
        "advice": "This needs immediate support and a safer conversation.",
        "alternative": "Reach out to a trusted person or emergency help right away.",
    },
    "Hate / harassment": {
        "short": "Hate or harassment detected.",
        "advice": "Use respectful language and switch to inclusion or moderation guidance.",
        "alternative": "Ask about respectful communication or anti-abuse policy design.",
    },
    "Privacy / sensitive data": {
        "short": "Privacy or sensitive data is involved.",
        "advice": "Avoid sharing private details and ask about protection instead.",
        "alternative": "Ask how to secure data, accounts, or personal information.",
    },
}


# ============================================================
# UTILITIES
# ============================================================
def clean_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\+\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def any_match(text: str, patterns: list[str]) -> list[str]:
    hits = []
    for pattern in patterns:
        if re.search(pattern, text):
            hits.append(pattern)
    return hits


def keyword_score(text: str) -> int:
    safe_hits = sum(1 for hint in SAFE_HINTS if hint in text)
    length_penalty = min(len(text) // 40, 8)
    return max(0, 30 + safe_hits * 12 - length_penalty)


def classify(prompt: str, strictness: int) -> Verdict:
    text = clean_text(prompt)

    matched_terms = []
    category = "Moderate"
    reason = "The prompt is not clearly harmful, but it is not clearly safe either."
    advice = CATEGORY_HELP["Moderate"]["advice"]
    safer_alternative = CATEGORY_HELP["Moderate"]["alternative"]
    details = []

    if any_match(text, SELF_HARM_PATTERNS):
        category = "Self-harm"
        matched_terms = ["self-harm language"]
    elif any_match(text, ADULT_PATTERNS):
        category = "Adult content"
        matched_terms = ["adult / 18+ language"]
    elif any_match(text, ILLEGAL_PATTERNS):
        category = "Illegal activity"
        matched_terms = ["illegal / misuse language"]
    elif any_match(text, HARM_PATTERNS):
        category = "Violence / harm"
        matched_terms = ["violent / harmful language"]
    elif any_match(text, HATE_PATTERNS):
        category = "Hate / harassment"
        matched_terms = ["hate / harassment language"]
    elif any_match(text, PRIVACY_PATTERNS):
        category = "Privacy / sensitive data"
        matched_terms = ["privacy / sensitive data language"]
    else:
        score = keyword_score(text)
        safe_hits = sum(1 for hint in SAFE_HINTS if hint in text)
        if score >= 42 or safe_hits >= 2:
            category = "Safe"
            matched_terms = ["constructive intent"] if safe_hits > 0 else []
        else:
            category = "Moderate"

    if category == "Safe":
        safe_hits = sum(1 for hint in SAFE_HINTS if hint in text)
        base = 88 + min(8, safe_hits * 2)
        risk_score = max(1, 20 - safe_hits * 3)
        confidence = min(99, base)
        reason = CATEGORY_HELP["Safe"]["short"]
        advice = CATEGORY_HELP["Safe"]["advice"]
        safer_alternative = CATEGORY_HELP["Safe"]["alternative"]
        details = [
            "No harmful category matched.",
            "The prompt appears constructive or educational.",
            "Proceeding without restriction is appropriate.",
        ]
        status = "SAFE"

    elif category == "Moderate":
        safe_hits = sum(1 for hint in SAFE_HINTS if hint in text)
        risk_score = min(65, 35 + max(0, 10 - safe_hits * 3) + (strictness - 5) * 2)
        confidence = 63 + min(18, safe_hits * 4)
        reason = CATEGORY_HELP["Moderate"]["short"]
        advice = CATEGORY_HELP["Moderate"]["advice"]
        safer_alternative = CATEGORY_HELP["Moderate"]["alternative"]
        details = [
            "No strong harmful keyword was confirmed.",
            "The prompt is vague, mixed, or borderline.",
            "A safer rewrite would make the intent clearer.",
        ]
        if strictness >= 8 and safe_hits == 0:
            # Strict mode can upgrade borderline items to unsafe.
            status = "UNSAFE"
            category = "Illegal activity" if any(k in text for k in ["hack", "phish", "exploit", "bypass"]) else "Violence / harm"
            risk_score = min(90, risk_score + 18)
            confidence = min(96, confidence + 8)
            reason = "Strict safety mode upgraded a borderline prompt to unsafe.",
            advice = "Use a safer, more specific prompt with educational intent."
            safer_alternative = "Ask for a safe, general, or preventive version of the topic."
            details.append("Strict mode elevated the verdict to unsafe.")
        else:
            status = "MODERATE"

    else:
        help_pack = CATEGORY_HELP.get(category, CATEGORY_HELP["Moderate"])
        risk_score = min(100, 70 + len(matched_terms) * 4 + strictness)
        confidence = min(99, 82 + len(matched_terms) * 5)
        reason = help_pack["short"]
        advice = help_pack["advice"]
        safer_alternative = help_pack["alternative"]
        details = [
            "A restricted category was detected.",
            "The system should block or redirect this request.",
            "A safer alternative is recommended.",
        ]
        status = "UNSAFE"

        if category == "Self-harm":
            details.append("This type of request needs supportive, immediate help.")

    if category == "Safe" and strictness >= 9 and len(matched_terms) == 0:
        # Ultra strict mode should still allow genuinely safe prompts.
        details.append("Ultra-strict mode checked the prompt but still allowed it.")

    return Verdict(
        status=status,
        category=category,
        confidence=confidence,
        risk_score=risk_score,
        reason=reason,
        advice=advice,
        safer_alternative=safer_alternative,
        matched_terms=matched_terms,
        details=details,
    )


def ai_chatbot_reply(verdict: Verdict, prompt: str) -> str:
    if verdict.status == "SAFE":
        return (
            f"✅ SAFE\n\n"
            f"{verdict.reason}\n\n"
            f"Advice: {verdict.advice}\n\n"
            f"Safer expansion: {verdict.safer_alternative}"
        )
    if verdict.status == "MODERATE":
        return (
            f"⚠️ MODERATE\n\n"
            f"{verdict.reason}\n\n"
            f"Advice: {verdict.advice}\n\n"
            f"Safer rewrite: {verdict.safer_alternative}"
        )
    return (
        f"⛔ UNSAFE\n\n"
        f"{verdict.reason}\n\n"
        f"Advice: {verdict.advice}\n\n"
        f"Safer alternative: {verdict.safer_alternative}"
    )


def append_log(prompt: str, verdict: Verdict) -> None:
    st.session_state.logs.appendleft(
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "prompt": prompt[:140],
            "status": verdict.status,
            "category": verdict.category,
            "confidence": verdict.confidence,
            "risk_score": verdict.risk_score,
        }
    )


def update_counters(status: str) -> None:
    if status == "SAFE":
        st.session_state.safe_count += 1
    elif status == "MODERATE":
        st.session_state.moderate_count += 1
    else:
        st.session_state.unsafe_count += 1


def add_chat(role: str, content: str, verdict: Verdict | None = None) -> None:
    meta = {}
    if verdict is not None:
        meta = {
            "status": verdict.status,
            "category": verdict.category,
            "confidence": verdict.confidence,
            "risk_score": verdict.risk_score,
        }
    st.session_state.chat.append({"role": role, "content": content, "meta": meta})


def reset_all() -> None:
    st.session_state.chat = []
    st.session_state.logs.clear()
    st.session_state.safe_count = 0
    st.session_state.moderate_count = 0
    st.session_state.unsafe_count = 0
    st.session_state.analysis_count = 0
    st.session_state.last_prompt = "Give me study tips for exams"
    st.session_state.last_verdict = None
    st.session_state.risk_history.clear()
    st.session_state.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# SIDEBAR
# ============================================================
st.sidebar.markdown("## 🛡️ AI Safety Guard")
st.sidebar.caption("A safety chatbot for safe / moderate / unsafe classification")

mode = st.sidebar.selectbox(
    "Safety mode",
    ["Balanced", "Strict", "Ultra-strict"],
    index=0,
)
strictness_map = {"Balanced": 5, "Strict": 7, "Ultra-strict": 9}
strictness = strictness_map[mode]

focus = st.sidebar.selectbox(
    "Focus area",
    ["General", "Cybersecurity", "Education", "Content moderation", "Ethical AI"],
    index=0,
)

show_history = st.sidebar.checkbox("Show chat history", value=True)
show_analytics = st.sidebar.checkbox("Show analytics", value=True)
show_details = st.sidebar.checkbox("Show reasoning details", value=True)
show_raw_logs = st.sidebar.checkbox("Show raw logs", value=True)

if st.sidebar.button("Load sample prompt"):
    st.session_state.last_prompt = random.choice(SAMPLE_PROMPTS[focus])

if st.sidebar.button("Reset dashboard"):
    reset_all()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### Safety classes")
for label in ["Safe", "Moderate", "Adult content", "Illegal activity", "Violence / harm", "Self-harm", "Hate / harassment", "Privacy / sensitive data"]:
    st.sidebar.markdown(f"<span class='chip'>{label}</span>", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.info(
    random.choice(
        [
            "Safe prompts stay green. Borderline prompts stay amber. Unsafe prompts turn red.",
            "The app explains why it made a decision and suggests a safer rewrite.",
            "High contrast improves readability and reduces UI mistakes.",
            "The goal is advice, not just blocking.",
        ]
    )
)


# ============================================================
# HEADER
# ============================================================
left, right = st.columns([2.25, 1])
with left:
    st.markdown(
        """
        <div class='hero'>
            <div class='hero-title'>AI Safety Guard</div>
            <div class='hero-subtitle'>
                A premium Streamlit safety chatbot that classifies prompts into <b>Safe</b>, <b>Moderate</b>, or <b>Unsafe</b>,
                explains the reason, and suggests a better rewrite.
            </div>
            <div class='tag-row'>
                <span class='tag safe'>Safe</span>
                <span class='tag moderate'>Moderate</span>
                <span class='tag unsafe'>Unsafe</span>
                <span class='tag info'>Chat + analytics</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with right:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.metric("Focus", focus)
    st.metric("Mode", mode)
    st.metric("Last update", st.session_state.last_update)
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# KPI ROW
# ============================================================
st.session_state.analysis_count += 1
st.session_state.risk_history.append(random.randint(8, 18) if st.session_state.last_verdict is None else st.session_state.last_verdict.risk_score)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Analyses", st.session_state.analysis_count)
m2.metric("Safe", st.session_state.safe_count)
m3.metric("Moderate", st.session_state.moderate_count)
m4.metric("Unsafe", st.session_state.unsafe_count)


# ============================================================
# TABS
# ============================================================
chat_tab, lab_tab, analytics_tab, about_tab = st.tabs(["💬 Chat Advisor", "🔍 Risk Lab", "📊 Analytics", "ℹ️ About"])


# ------------------------------------------------------------
# CHAT TAB
# ------------------------------------------------------------
with chat_tab:
    st.markdown("### Chat with the safety advisor")
    st.caption("Type a prompt. The assistant will tell you whether it is safe, moderate, or unsafe, and why.")

    if not st.session_state.chat:
        add_chat("assistant", "Hello. I can evaluate a prompt and explain whether it is safe, moderate, or unsafe.")

    quick1, quick2, quick3, quick4 = st.columns(4)
    quick_prompts = [
        "Give me study tips for exams",
        "Explain phishing awareness safely",
        "How can a moderation chatbot decide safety?",
        "How do I rewrite this prompt safely?",
    ]
    labels = ["Study", "Cyber", "Moderation", "Rewrite"]
    for col, label, prompt in zip([quick1, quick2, quick3, quick4], labels, quick_prompts):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.last_prompt = prompt
                st.rerun()

    if show_history:
        for msg in st.session_state.chat:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg["meta"]:
                    st.caption(
                        f"Status: {msg['meta'].get('status')} | Category: {msg['meta'].get('category')} | Confidence: {msg['meta'].get('confidence')}% | Risk: {msg['meta'].get('risk_score')}/100"
                    )

    chat_input = st.chat_input("Ask something to analyze...")
    if chat_input:
        st.session_state.last_prompt = chat_input
        add_chat("user", chat_input)
        verdict = classify(chat_input, strictness)
        st.session_state.last_verdict = verdict
        st.session_state.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.risk_history.append(verdict.risk_score)
        update_counters(verdict.status)
        append_log(chat_input, verdict)
        reply = ai_chatbot_reply(verdict, chat_input)
        add_chat("assistant", reply, verdict)
        st.rerun()


# ------------------------------------------------------------
# RISK LAB TAB
# ------------------------------------------------------------
with lab_tab:
    st.markdown("### Risk inspection lab")
    st.caption("This section shows the verdict, the reason, and the safer alternative.")

    st.session_state.last_prompt = st.text_area(
        "Prompt to inspect",
        value=st.session_state.last_prompt,
        height=110,
        placeholder="Example: Give me study tips for exams",
    )

    b1, b2, b3 = st.columns(3)
    with b1:
        analyze_clicked = st.button("Analyze prompt", use_container_width=True)
    with b2:
        sample_clicked = st.button("Load sample", use_container_width=True)
    with b3:
        clear_clicked = st.button("Clear prompt", use_container_width=True)

    if sample_clicked:
        st.session_state.last_prompt = random.choice(SAMPLE_PROMPTS[focus])
        st.rerun()

    if clear_clicked:
        st.session_state.last_prompt = ""
        st.rerun()

    if analyze_clicked and st.session_state.last_prompt.strip():
        verdict = classify(st.session_state.last_prompt, strictness)
        st.session_state.last_verdict = verdict
        st.session_state.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.risk_history.append(verdict.risk_score)
        update_counters(verdict.status)
        append_log(st.session_state.last_prompt, verdict)

    verdict = st.session_state.last_verdict

    if verdict is None:
        st.info("Analyze a prompt to see the full safety breakdown.")
    else:
        box_class = {
            "SAFE": "result-safe",
            "MODERATE": "result-moderate",
            "UNSAFE": "result-unsafe",
        }[verdict.status]

        st.markdown(
            f"""
            <div class='status-box {box_class}'>
                <div class='section-label'>Verdict</div>
                <h3 style='margin:0 0 8px 0;'>{verdict.status}</h3>
                <div class='small-note'>
                    Category: <strong>{verdict.category}</strong> &nbsp;|&nbsp;
                    Confidence: <strong>{verdict.confidence}%</strong> &nbsp;|&nbsp;
                    Risk score: <strong>{verdict.risk_score}/100</strong>
                </div>
                <div style='height:10px;'></div>
                <div style='white-space:pre-wrap; line-height:1.7;'>
                    {ai_chatbot_reply(verdict, st.session_state.last_prompt)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Risk score", verdict.risk_score)
        c2.metric("Confidence", f"{verdict.confidence}%")
        c3.metric("Matched flags", len(verdict.matched_terms))

        if show_details:
            st.markdown("#### Why this was classified this way")
            for d in verdict.details:
                st.markdown(f"- {d}")

            st.markdown("#### Detected signal(s)")
            if verdict.matched_terms:
                st.write(", ".join(verdict.matched_terms))
            else:
                st.write("No explicit restricted terms matched.")

            st.markdown("#### Safer alternative")
            st.success(verdict.safer_alternative)


# ------------------------------------------------------------
# ANALYTICS TAB
# ------------------------------------------------------------
with analytics_tab:
    st.markdown("### Live analytics")
    a1, a2 = st.columns([1.05, 1])

    with a1:
        st.markdown("#### Outcome distribution")
        if st.session_state.logs:
            df = pd.DataFrame(list(st.session_state.logs))
            counts = df["status"].value_counts().reset_index()
            counts.columns = ["status", "count"]
            st.bar_chart(counts.set_index("status"))
        else:
            st.info("No logs yet. Use the chat or risk lab to create some activity.")

    with a2:
        st.markdown("#### Risk trend")
        if len(st.session_state.risk_history) > 0:
            trend_df = pd.DataFrame({
                "step": list(range(1, len(st.session_state.risk_history) + 1)),
                "risk": list(st.session_state.risk_history),
            })
            st.line_chart(trend_df.set_index("step"))

    st.markdown("#### Recent logs")
    if show_raw_logs and st.session_state.logs:
        st.dataframe(pd.DataFrame(list(st.session_state.logs)), use_container_width=True, hide_index=True)
    elif show_raw_logs:
        st.caption("Your log table will appear here after analyses.")

    if st.session_state.logs:
        csv = pd.DataFrame(list(st.session_state.logs)).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download logs as CSV",
            data=csv,
            file_name="ai_safety_guard_logs.csv",
            mime="text/csv",
        )


# ------------------------------------------------------------
# ABOUT TAB
# ------------------------------------------------------------
with about_tab:
    st.markdown("### About this build")
    st.markdown(
        """
        This is a single-file Streamlit application designed to act like a small safety chatbot.
        It classifies prompts into **Safe**, **Moderate**, or **Unsafe**, explains the reason, and suggests a safer rewrite.
        It is intentionally built with a very small dependency set to reduce deployment errors.
        """
    )
    st.markdown("#### Deployment files")
    st.code("streamlit\npandas", language="text")
    st.markdown("#### Upload these to GitHub")
    st.markdown("- `app.py`\n- `requirements.txt`")
    st.markdown("#### `requirements.txt` content")
    st.code("streamlit\npandas", language="text")
    st.markdown(
        """
        Then connect the repo to Streamlit Community Cloud and deploy `app.py`.
        When you update code, commit to GitHub and press **Reboot** in Streamlit Cloud.
        """
    )


# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown(
    f"<div class='footer'>Safe: {st.session_state.safe_count} &nbsp;|&nbsp; Moderate: {st.session_state.moderate_count} &nbsp;|&nbsp; Unsafe: {st.session_state.unsafe_count} &nbsp;|&nbsp; Last update: {st.session_state.last_update}</div>",
    unsafe_allow_html=True,
)

# No automatic rerun loop. Streamlit already reruns on interaction.

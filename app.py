import html
import streamlit as st
from openai import OpenAI
from datetime import datetime

MAX_NOTES_CHARS = 8000  # ~2000 tokens — prevents abuse & runaway costs

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Meeting Notes",
    page_icon="📋",
    layout="centered",
)

# ── Design system ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=DM+Serif+Display&display=swap');

/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #F7F6F3 !important;
    color: #1a1a1a;
    font-family: 'Inter', sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.5rem; max-width: 740px; }

/* ── Page header ── */
.page-header {
    border-bottom: 2px solid #1a1a1a;
    padding-bottom: 1rem;
    margin-bottom: 2rem;
}
.page-header h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 2rem;
    font-weight: 400;
    letter-spacing: -0.02em;
    margin: 0;
    color: #1a1a1a;
}
.page-header p {
    font-size: 0.85rem;
    color: #888;
    margin: 0.25rem 0 0;
    font-weight: 400;
}

/* ── Labels ── */
label,
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label,
[data-testid="stSelectbox"] label {
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    color: #555 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
}

/* ── Textarea ── */
textarea,
[data-testid="stTextArea"] textarea {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 1px solid #ddd !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    color: #1a1a1a !important;
    -webkit-text-fill-color: #1a1a1a !important;
}
textarea:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: #1a1a1a !important;
    box-shadow: none !important;
}
textarea::placeholder {
    color: #aaa !important;
    -webkit-text-fill-color: #aaa !important;
    opacity: 1 !important;
}

/* ── Text & password inputs ── */
input,
input[type="text"],
input[type="password"],
[data-testid="stTextInput"] input {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 1px solid #ddd !important;
    border-radius: 6px !important;
    font-size: 0.9rem !important;
    color: #1a1a1a !important;
    -webkit-text-fill-color: #1a1a1a !important;
}
input:focus,
[data-testid="stTextInput"] input:focus {
    border-color: #1a1a1a !important;
    box-shadow: none !important;
}
input::placeholder {
    color: #aaa !important;
    -webkit-text-fill-color: #aaa !important;
    opacity: 1 !important;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
    background: #ffffff !important;
    border: 1px solid #ddd !important;
    border-radius: 6px !important;
    color: #1a1a1a !important;
}

/* Prevent Streamlit wrapper backgrounds bleeding through */
[data-testid="stTextInput"] > div,
[data-testid="stTextArea"] > div,
.stTextInput > div,
.stTextArea > div {
    background: transparent !important;
    border: none !important;
}

/* ── Primary button ── */
div[data-testid="stButton"] > button[kind="primary"] {
    background: #1a1a1a !important;
    color: #fff !important;
    border: none !important;
    border-radius: 6px !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    padding: 0.6rem 1.5rem !important;
    transition: opacity 0.15s !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover { opacity: 0.85 !important; }

/* ── Secondary button (Summarize again) ── */
div[data-testid="stButton"] > button:not([kind="primary"]) {
    background: transparent !important;
    border: 1px solid #ccc !important;
    color: #555 !important;
    border-radius: 6px !important;
    font-size: 0.85rem !important;
}
div[data-testid="stButton"] > button:not([kind="primary"]):hover {
    border-color: #1a1a1a !important;
    color: #1a1a1a !important;
}

/* ── Output document ── */
.doc-wrapper {
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 2rem 2.25rem;
    margin-top: 1.5rem;
}
.doc-stamp {
    font-size: 0.7rem;
    color: #bbb;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 1.25rem;
    font-weight: 500;
}
.doc-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.3rem;
    color: #1a1a1a;
    margin-bottom: 1.25rem;
}
.doc-section-title {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #888;
    margin: 1.5rem 0 0.4rem;
    padding-top: 1.25rem;
    border-top: 1px solid #eee;
}
.doc-content {
    font-size: 0.92rem;
    line-height: 1.75;
    color: #222;
}
.doc-content ul { padding-left: 1.2rem; margin: 0.25rem 0; }
.doc-content li { margin-bottom: 0.2rem; }
.doc-footer {
    margin-top: 2rem;
    padding-top: 1rem;
    border-top: 1px solid #eee;
    font-size: 0.75rem;
    color: #bbb;
}

/* ── Divider ── */
hr { border-color: #e5e5e5; margin: 1.5rem 0; }

/* ── Download button ── */
div[data-testid="stDownloadButton"] button {
    background: transparent !important;
    border: 1px solid #ccc !important;
    color: #555 !important;
    border-radius: 6px !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
}
div[data-testid="stDownloadButton"] button:hover {
    border-color: #1a1a1a !important;
    color: #1a1a1a !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def summarize_notes(client: OpenAI, notes: str, meeting_title: str, language: str) -> dict:
    lang_instruction = "Respond in Turkish." if language == "Türkçe" else "Respond in English."

    system_msg = (
        "You are a senior executive assistant with 15 years of experience. "
        "You turn raw meeting notes into clean, structured internal documents. "
        "Your summaries are concise, professional, and immediately actionable. "
        "No filler. No AI preambles. Just the document."
    )

    user_msg = f"""Turn the following meeting notes into a structured summary document.

Meeting title: {meeting_title if meeting_title else "Team Meeting"}
{lang_instruction}

Structure your output EXACTLY as follows (use these exact section headers):

OVERVIEW
[2-3 sentence summary of what the meeting was about and what was decided overall]

KEY DECISIONS
[Bullet list of decisions made — only confirmed decisions, not discussions]

ACTION ITEMS
[Bullet list in format: • [Owner] — [Task] — [Deadline if mentioned]]

OPEN QUESTIONS
[Bullet list of unresolved topics or things needing follow-up — if none, write "None identified"]

---
MEETING NOTES:
{notes}"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.3,
        max_tokens=1000,
    )

    raw = response.choices[0].message.content.strip()

    sections = {"OVERVIEW": "", "KEY DECISIONS": "", "ACTION ITEMS": "", "OPEN QUESTIONS": ""}
    current = None
    buffer = []

    for line in raw.splitlines():
        line_upper = line.strip().upper()
        if line_upper in sections:
            if current:
                sections[current] = "\n".join(buffer).strip()
            current = line_upper
            buffer = []
        else:
            if current:
                buffer.append(line)

    if current:
        sections[current] = "\n".join(buffer).strip()

    return sections


def render_section(title: str, content: str) -> str:
    if not content:
        return ""
    lines = content.strip().splitlines()
    html_lines = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        safe = html.escape(stripped)
        if stripped.startswith("•") or stripped.startswith("-"):
            html_lines.append(f"<li>{safe.lstrip('•-').strip()}</li>")
        else:
            html_lines.append(f"<p style='margin:0 0 0.3rem'>{safe}</p>")

    inner = ""
    in_list = False
    for item in html_lines:
        if item.startswith("<li>"):
            if not in_list:
                inner += "<ul>"
                in_list = True
            inner += item
        else:
            if in_list:
                inner += "</ul>"
                in_list = False
            inner += item
    if in_list:
        inner += "</ul>"

    return f'<div class="doc-section-title">{title}</div><div class="doc-content">{inner}</div>'


def build_text_export(title: str, sections: dict, timestamp: str) -> str:
    lines = [
        f"{title}",
        f"Generated: {timestamp}",
        "=" * 50,
        "",
    ]
    for section, content in sections.items():
        lines.append(section)
        lines.append("-" * len(section))
        lines.append(content)
        lines.append("")
    return "\n".join(lines)


# ── UI ────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-header">
    <h1>Meeting Notes</h1>
    <p>Paste your raw notes — get a clean, shareable summary.</p>
</div>
""", unsafe_allow_html=True)

api_key = st.text_input(
    "OpenAI API Key",
    type="password",
    placeholder="sk-...",
    help="Used only for this session. Never stored.",
)

st.divider()

col1, col2 = st.columns([2, 1])
with col1:
    meeting_title = st.text_input(
        "Meeting title (optional)",
        placeholder="e.g. Q3 Product Review",
    )
with col2:
    language = st.selectbox("Output language", ["English", "Türkçe"])

notes_input = st.text_area(
    "Raw meeting notes",
    placeholder=(
        "Paste everything here — messy is fine.\n\n"
        "E.g.:\n"
        "- john said we need to ship by aug 1\n"
        "- budget still not confirmed\n"
        "- sarah will handle design review\n"
        "- discussed moving standup to 10am, decided yes"
    ),
    height=220,
)

summarize_btn = st.button("Summarize notes →", type="primary", use_container_width=True)

# ── Logic ─────────────────────────────────────────────────────────────────────
if summarize_btn:
    if not api_key:
        st.error("Enter your OpenAI API key to continue.")
    elif not notes_input.strip():
        st.warning("Add some meeting notes first.")
    elif len(notes_input) > MAX_NOTES_CHARS:
        st.error(f"Notes too long ({len(notes_input):,} chars). Please keep under {MAX_NOTES_CHARS:,} characters.")
    else:
        with st.spinner("Organizing your notes..."):
            try:
                client = OpenAI(api_key=api_key)
                sections = summarize_notes(client, notes_input, meeting_title, language)
                st.session_state["sections"] = sections
                st.session_state["meeting_title"] = meeting_title or "Meeting Summary"
                st.session_state["timestamp"] = datetime.now().strftime("%B %d, %Y · %H:%M")
            except Exception as e:
                st.error(f"Something went wrong: {e}")

# ── Output ────────────────────────────────────────────────────────────────────
if "sections" in st.session_state:
    secs = st.session_state["sections"]
    title = st.session_state["meeting_title"]
    ts = st.session_state["timestamp"]
    safe_title = html.escape(title)

    doc_html = f"""
    <div class="doc-wrapper">
        <div class="doc-stamp">{ts}</div>
        <div class="doc-title">{safe_title}</div>
        {render_section("Overview", secs.get("OVERVIEW", ""))}
        {render_section("Key Decisions", secs.get("KEY DECISIONS", ""))}
        {render_section("Action Items", secs.get("ACTION ITEMS", ""))}
        {render_section("Open Questions", secs.get("OPEN QUESTIONS", ""))}
        <div class="doc-footer">Generated with Meeting Notes Summarizer</div>
    </div>
    """
    st.markdown(doc_html, unsafe_allow_html=True)

    export_text = build_text_export(title, secs, ts)

    col_a, col_b = st.columns([1, 1])
    with col_a:
        st.download_button(
            "⬇ Download as .txt",
            data=export_text,
            file_name=f"{title.lower().replace(' ', '_')}_summary.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with col_b:
        if st.button("↺ Summarize again", use_container_width=True):
            del st.session_state["sections"]
            st.rerun()

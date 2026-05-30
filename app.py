"""
app.py — DataTalk Streamlit Entry Point
"""

import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv

from profiler import profile_csv
from context_builder import build_context
from chain import build_chain
from executor import execute_code, get_executed_code
from utils import auto_chart, download_button, summarise_df

load_dotenv()

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DataTalk",
    page_icon="🗂️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');
:root {
    --bg: #0d0f14; --surface: #151820; --border: #252a35;
    --accent: #00e5a0; --accent2: #4f8cff;
    --text: #e8eaf0; --muted: #6b7280; --radius: 10px;
}
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important; color: var(--text) !important;
    font-family: 'Syne', sans-serif !important;
}
[data-testid="stSidebar"] { background: var(--surface) !important; border-right: 1px solid var(--border) !important; }
h1 { color: var(--accent) !important; font-family: 'Syne', sans-serif !important; font-weight: 800 !important; letter-spacing: -1px; }
h2, h3 { font-family: 'Syne', sans-serif !important; font-weight: 700 !important; }
[data-testid="stChatMessage"] {
    background: var(--surface) !important; border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important; margin-bottom: 8px !important;
}
[data-testid="stChatInputTextArea"] {
    background: var(--surface) !important; border: 1px solid var(--border) !important;
    color: var(--text) !important; font-family: 'Space Mono', monospace !important;
    border-radius: var(--radius) !important;
}
.stButton > button {
    background: var(--accent) !important; color: #000 !important;
    font-family: 'Space Mono', monospace !important; font-weight: 700 !important;
    border: none !important; border-radius: 6px !important;
}
code, pre {
    font-family: 'Space Mono', monospace !important; background: #0a0c10 !important;
    border: 1px solid var(--border) !important; color: var(--accent) !important;
    border-radius: 6px !important; font-size: 0.8rem !important;
}
[data-testid="stMetricValue"] { color: var(--accent) !important; font-family: 'Space Mono', monospace !important; }
[data-testid="stFileUploader"] {
    border: 1.5px dashed var(--border) !important; border-radius: var(--radius) !important;
    background: rgba(0,229,160,0.03) !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────────────────────
for key, default in {
    "messages": [],
    "df": None,
    "schema": None,
    "context": None,
    "chain": None,
    "filename": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🗂️ DataTalk")
    st.caption("Chat with your CSV in plain English")
    st.divider()

    # Groq API Key
    st.markdown("**🔑 Groq API Key**")
    groq_key = st.text_input("Groq Key", type="password",
                              placeholder="gsk_...", label_visibility="collapsed")
    if groq_key:
        os.environ["GROQ_API_KEY"] = groq_key
        st.success("Groq key saved ✓")
    elif os.environ.get("GROQ_API_KEY"):
        st.info("Using key from .env ✓")

    st.divider()

    # File upload
    st.markdown("**📂 Upload CSV**")
    uploaded = st.file_uploader("", type=["csv"], label_visibility="collapsed")

    if uploaded and uploaded.name != st.session_state.filename:
        with st.spinner("Profiling CSV…"):
            df = pd.read_csv(uploaded)
            schema = profile_csv(df)
            context = build_context(df, schema)

        st.session_state.df = df
        st.session_state.schema = schema
        st.session_state.context = context
        st.session_state.chain = None
        st.session_state.messages = []
        st.session_state.filename = uploaded.name
        st.success(f"Loaded `{uploaded.name}`")

        c1, c2 = st.columns(2)
        c1.metric("Rows", f"{len(df):,}")
        c2.metric("Cols", len(df.columns))

    if st.session_state.schema:
        with st.expander("📋 Columns", expanded=False):
            for col in st.session_state.schema:
                null_tag = f" ⚠️{col['nulls']}" if col["nulls"] else ""
                st.markdown(f"`{col['name']}` — *{col['dtype']}*{null_tag}")

    st.divider()

    if st.session_state.df is not None:
        st.markdown("**💡 Try asking**")
        suggestions = [
            "Show me the first 5 rows",
            "What columns have missing values?",
            "What is the average of each numeric column?",
            "Show a count of unique values per column",
            "Which rows have the highest values?",
        ]
        for s in suggestions:
            if st.button(s, key=f"sug_{s}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": s})
                st.rerun()

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ── Main ───────────────────────────────────────────────────────────────────────
st.markdown("# DataTalk")
st.markdown(
    '<p style="color:#6b7280;font-family:\'Space Mono\',monospace;font-size:0.84rem;margin-top:-0.8rem">'
    'Upload a CSV → Ask in plain English → LLM writes Pandas → You get answers</p>',
    unsafe_allow_html=True,
)

# Gate: need a file
if st.session_state.df is None:
    st.divider()
    col1, col2, col3 = st.columns(3)
    col1.markdown("**📤 1. Upload**\nAny CSV file — sales data, survey results, logs, anything.")
    col2.markdown("**💬 2. Ask**\nPlain English questions. No SQL, no code needed.")
    col3.markdown("**📊 3. Explore**\nGet answers, tables, and charts automatically.")
    st.divider()
    st.info("👈 Upload a CSV in the sidebar to begin.", icon="📂")
    st.stop()

# Gate: need API key
if not os.getenv("GROQ_API_KEY"):
    st.warning("⚠️ Add your Groq API key in the sidebar to start chatting.", icon="🔑")
    st.stop()

# Build chain lazily
if st.session_state.chain is None:
    with st.spinner("Initialising LangChain + Groq…"):
        st.session_state.chain = build_chain(st.session_state.context)

# Dataset summary
with st.expander(f"📋 Dataset Summary — {st.session_state.filename}", expanded=False):
    st.markdown(summarise_df(st.session_state.df))
    st.dataframe(st.session_state.df.head(10), use_container_width=True, height=220)

st.divider()

# ── Render chat history ────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("show_df") is not None:
            try:
                st.dataframe(pd.DataFrame(msg["show_df"]), use_container_width=True)
            except Exception:
                pass
        if msg.get("code"):
            with st.expander("See generated code", expanded=False):
                st.code(msg["code"], language="python")


# ── Chat input ─────────────────────────────────────────────────────────────────
if question := st.chat_input("Ask anything about your data…"):
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            response = st.session_state.chain.invoke({
                "context": st.session_state.context,
                "question": question,
            })
            raw_code = response.content

            result = execute_code(
                raw_code,
                st.session_state.df,
                context=st.session_state.context,
            )

        clean_code = get_executed_code(raw_code)
        show_df = None

        if isinstance(result, str) and result.startswith("❌"):
            st.error(result)
            answer = result

        elif isinstance(result, pd.DataFrame):
            answer = f"Here are the results — **{len(result):,} rows × {result.shape[1]} columns**:"
            st.markdown(answer)
            st.dataframe(result, use_container_width=True)
            show_df = result.head(500).to_dict()
            auto_chart(result, question)
            download_button(result, filename="result.csv")

        elif isinstance(result, pd.Series):
            answer = f"Here are the results — **{len(result):,} values**:"
            st.markdown(answer)
            df_show = result.reset_index()
            df_show.columns = [str(c) for c in df_show.columns]
            st.dataframe(df_show, use_container_width=True)
            show_df = df_show.head(500).to_dict()
            auto_chart(result, question)
            download_button(result, filename="result.csv")

        elif isinstance(result, (list, tuple)):
            answer = f"**Result:** {result[:20]}" + (" …" if len(result) > 20 else "")
            st.markdown(answer)

        else:
            answer = f"**Result:** `{result}`"
            st.markdown(answer)

        with st.expander("See generated code", expanded=False):
            st.code(clean_code, language="python")

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "code": clean_code,
            "show_df": show_df,
        })
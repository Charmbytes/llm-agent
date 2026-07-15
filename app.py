"""Streamlit chat UI for llm-agent with live streaming and memory."""

import uuid

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from agent.core import TaskAgent  # noqa: E402
from agent.memory import list_sessions, load_history, save_turn  # noqa: E402

st.set_page_config(page_title="LLM Agent", page_icon="🤖", layout="wide")

# ── sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🤖 LLM Agent")
    st.caption("Powered by Groq · LangChain · LangGraph")

    st.divider()
    st.subheader("Session")
    sessions = list_sessions()
    if sessions:
        choice = st.selectbox("Load past session", ["— new session —"] + sessions)
        if choice != "— new session —":
            if st.button("Load"):
                st.session_state.session_id = choice
                st.session_state.messages = load_history(choice)
                st.rerun()
    if st.button("New session", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("Available tools")
    tools_info = [
        ("🔍", "web_search", "Real DuckDuckGo search"),
        ("🌤️", "get_weather", "Live weather via wttr.in"),
        ("🧮", "calculate", "Safe math expression eval"),
        ("📧", "list_emails / get_email / draft_reply", "Demo inbox *(simulated)*"),
        ("📅", "list_events / create_event", "Demo calendar *(simulated)*"),
        ("📁", "read_file / write_file / list_files", "Local workspace/"),
    ]
    for icon, name, desc in tools_info:
        st.markdown(f"{icon} **{name}**  \n{desc}")

    st.divider()
    st.info(
        "📌 **Note:** Emails and calendar meetings are **simulated demo data** — "
        "no real inbox or calendar is connected. All other tools (search, weather, "
        "calculator, file I/O) use live data.",
        icon=None,
    )

# ── session init ─────────────────────────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = TaskAgent()

# ── main chat area ────────────────────────────────────────────────────────────
st.header("Chat", divider="gray")
st.caption(f"Session `{st.session_state.session_id}`")
st.caption("⚠️ Emails and calendar meetings shown by this agent are **simulated demo data**, not your real inbox or calendar.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

goal = st.chat_input("Give me a goal…  e.g. 'Find the weather in Tokyo and save it to a file'")

if goal:
    st.session_state.messages.append({"role": "user", "content": goal})
    with st.chat_message("user"):
        st.markdown(goal)

    with st.chat_message("assistant"):
        tool_log = []
        answer_parts = []

        steps_placeholder = st.empty()
        answer_placeholder = st.empty()

        history = [m for m in st.session_state.messages if m["role"] != "user" or m["content"] != goal]

        for event_type, content in st.session_state.agent.stream_run(goal, history=history[:-1]):
            if event_type == "tool_call":
                tool_log.append(("call", content))
                with steps_placeholder.container():
                    with st.expander(f"🔧 Tool calls ({len([x for x in tool_log if x[0]=='call'])})", expanded=True):
                        for kind, text in tool_log:
                            if kind == "call":
                                st.code(f"▶ {text}", language="text")
                            else:
                                st.text(f"  ↳ {text}")

            elif event_type == "tool_result":
                tool_log.append(("result", content))
                with steps_placeholder.container():
                    with st.expander(f"🔧 Tool calls ({len([x for x in tool_log if x[0]=='call'])})", expanded=True):
                        for kind, text in tool_log:
                            if kind == "call":
                                st.code(f"▶ {text}", language="text")
                            else:
                                st.caption(f"  ↳ {text}")

            elif event_type == "answer":
                answer_parts.append(content)
                answer_placeholder.markdown("".join(answer_parts))

        final_answer = "".join(answer_parts) or "Done."

    st.session_state.messages.append({"role": "assistant", "content": final_answer})
    save_turn(st.session_state.session_id, goal, final_answer)

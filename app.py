import streamlit as st
from agent import run_agent

st.set_page_config(
    page_title="AI Code Fixer",
    page_icon="🔧",
    layout="wide"
)

st.title("🔧 AI Code Fixer")
st.write("Find, fix, and test Python bugs using an AI agent.")

repo_path = st.text_input(
    "Project Path",
    placeholder="E:/YourProject"
)

issue = st.text_area(
    "Describe the Issue",
    placeholder="Describe the bug you want to fix...",
    height=150
)

if st.button("Fix Bug", type="primary"):
    if not repo_path or not issue:
        st.warning("Please provide both the project path and issue.")
    else:
        with st.spinner("Agent is analyzing the project..."):
            result = run_agent(repo_path, issue)

        st.subheader("Agent Result")
        st.code(result)
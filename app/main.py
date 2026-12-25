import streamlit as st
from backend.database import get_supabase_client
st.set_page_config(
    page_title="Knowledge Intelligence Platform",
    page_icon="🧠",
    layout="wide",initial_sidebar_state="expanded"
)
st.title("Knowledge Intelligence Platform")

st.markdown(
    "An intelligent platform to organise, retrieve, "
    "and explore knowledge across your documents."
)
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Documents", "Chat", "Settings"]
)

if page == "Dashboard":
    st.header("Dashboard")
    st.write("Welcome to your Knowledge Intelligence Platform.")

elif page == "Documents":
    st.header("Document Management")

elif page == "Chat":
    st.header("Knowledge Assistant")

elif page == "Settings":
    st.header("Settings")

try:
    supabase = get_supabase_client()
    st.sidebar.success("Supabase connected")
except Exception as e:
    st.sidebar.error(f"Supabase connection failed: {e}")
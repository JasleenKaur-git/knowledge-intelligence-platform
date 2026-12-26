
import uuid

import streamlit as st

from backend.database import get_supabase_client
from app.auth_ui import show_auth_page
from app.auth_component import mount_auth_request


st.set_page_config(
    page_title="Knowledge Intelligence Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


def get_session_supabase_client():
    """Create one Supabase client per Streamlit session."""

    if "supabase_client" not in st.session_state:
        st.session_state.supabase_client = get_supabase_client()

    return st.session_state.supabase_client


def restore_user_session():
    """Check whether the browser has an existing authenticated session."""

    if st.session_state.get("session_check_complete"):
        return

    if "session_check_id" not in st.session_state:
        st.session_state.session_check_id = str(uuid.uuid4())

    result = mount_auth_request(
        path="/auth/session",
        method="GET",
        request_id=st.session_state.session_check_id,
    )

    response = result.get("response")

    if response is None:
        st.info("Checking your session...")
        st.stop()

    if response.get("success"):
        user_data = response["data"]

        st.session_state.user = {
            "id": user_data["user_id"],
            "email": user_data.get("email"),
        }

    st.session_state.session_check_complete = True
    st.rerun()


def show_dashboard():
    """Display the main application after login."""

    st.title("Knowledge Intelligence Platform")
    st.write("Welcome to your Knowledge Intelligence Platform.")

    st.sidebar.title("Navigation")

    page = st.sidebar.radio(
        "Go to",
        ["Dashboard", "Documents", "Chat", "Settings"],
    )

    if page == "Dashboard":
        st.header("Dashboard")

    elif page == "Documents":
        st.header("Document Management")

    elif page == "Chat":
        st.header("Knowledge Assistant")

    elif page == "Settings":
        st.header("Settings")

    if st.sidebar.button("Logout"):
        st.session_state.logout_request_id = str(uuid.uuid4())
        st.session_state.logout_pending = True
        st.rerun()

    if st.session_state.get("logout_pending"):
        result = mount_auth_request(
            path="/auth/logout",
            method="DELETE",
            request_id=st.session_state.logout_request_id,
        )

        response = result.get("response")

        if response is None:
            st.info("Logging out...")
            st.stop()

        st.session_state.pop("user", None)
        st.session_state.pop("logout_pending", None)
        st.session_state.pop("logout_request_id", None)
        st.session_state.session_check_complete = True

        st.rerun()


def main():
    """Initialise the application and route users by authentication state."""

    supabase = get_session_supabase_client()

    if "user" not in st.session_state:
        restore_user_session()

    if "user" not in st.session_state:
        show_auth_page(supabase)
    else:
        show_dashboard()


if __name__ == "__main__":
    main()

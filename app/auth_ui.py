
import uuid

import streamlit as st

from backend.authentication import (
    sign_up,
    request_password_reset,
)
from app.auth_component import mount_auth_request


def show_auth_page(supabase):
    """Display login, signup and password recovery forms."""

    st.title("Knowledge Intelligence Platform")
    st.caption("Your documents. Your knowledge. One place.")

    tab_login, tab_signup, tab_forgot = st.tabs(
        ["Login", "Sign Up", "Forgot Password"]
    )

    # Login form
    with tab_login:
        st.subheader("Welcome back")

        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")

            if submitted:
                if not email.strip() or not password:
                    st.error("Enter both email and password.")
                else:
                    st.session_state.pending_login = {
                        "email": email.strip(),
                        "password": password,
                        "request_id": str(uuid.uuid4()),
                    }

    # Send login request through the browser to FastAPI.
    pending_login = st.session_state.get("pending_login")

    if pending_login:
        result = mount_auth_request(
            path="/auth/login",
            method="POST",
            request_id=pending_login["request_id"],
            payload={
                "email": pending_login["email"],
                "password": pending_login["password"],
            },
        )

        response = result.get("response")

        if response:
            st.session_state.pop("pending_login", None)

            if response.get("success"):
                user_data = response["data"]

                st.session_state.user = {
                    "id": user_data["user_id"],
                    "email": user_data.get("email"),
                }

                st.rerun()
            else:
                st.error(
                    response.get("data", {}).get(
                        "detail",
                        "Login failed. Check your credentials.",
                    )
                )

    # Signup form
    with tab_signup:
        st.subheader("Create your account")

        with st.form("signup_form"):
            email = st.text_input("Email", key="signup_email")
            password = st.text_input(
                "Password",
                type="password",
                key="signup_password",
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password",
            )
            submitted = st.form_submit_button("Create Account")

            if submitted:
                if not email.strip():
                    st.error("Enter your email address.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")
                else:
                    try:
                        response = sign_up(
                            supabase,
                            email.strip(),
                            password,
                        )

                        if response.session:
                            # Do not establish a separate Streamlit login.
                            supabase.auth.sign_out({"scope": "local"})

                        st.success(
                            "Account created. Please confirm your email "
                            "if required, then log in."
                        )

                    except Exception:
                        st.error(
                            "Signup failed. Please check your details."
                        )

    # Password recovery form
    with tab_forgot:
        st.subheader("Reset your password")
        st.write("Enter your email address to receive a recovery link.")

        with st.form("forgot_password_form"):
            email = st.text_input("Email", key="forgot_email")
            submitted = st.form_submit_button("Send Reset Link")

            if submitted:
                try:
                    request_password_reset(supabase, email.strip())
                    st.success(
                        "If an account exists, a password reset email "
                        "has been sent."
                    )
                except Exception:
                    st.error(
                        "Unable to send reset email. Try again later."
                    )

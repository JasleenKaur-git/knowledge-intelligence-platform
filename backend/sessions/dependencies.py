
"""Provide authentication verification for protected API routes."""

import os

from fastapi import HTTPException, Request
from supabase import create_client

from backend.database import get_backend_supabase_client
from backend.sessions.manager import get_session, update_tokens


COOKIE_NAME = "kip_session"


def get_authenticated_user(request: Request) -> tuple[str, object]:
    """Verify the existing application session and return the user ID and backend client."""

    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
        )

    backend_client = get_backend_supabase_client()
    stored_session = get_session(backend_client, session_id)

    if not stored_session:
        raise HTTPException(
            status_code=401,
            detail="Session expired. Please log in again.",
        )

    try:
        auth_client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_ANON_KEY"),
        )

        auth_response = auth_client.auth.set_session(
            stored_session["access_token"],
            stored_session["refresh_token"],
        )

        if not auth_response.session or not auth_response.user:
            raise ValueError("Session verification failed.")

        # Preserve refreshed tokens if Supabase rotated them.
        update_tokens(
            backend_client,
            session_id,
            auth_response.session.access_token,
            auth_response.session.refresh_token,
        )

        return str(auth_response.user.id), backend_client

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Unable to verify session.",
        )

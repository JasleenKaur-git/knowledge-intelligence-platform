
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from supabase import Client

from backend.security.session_encryption import encrypt_token, decrypt_token


SESSION_DURATION_DAYS = 7


def create_session(
    supabase: Client,
    user_id: str,
    access_token: str,
    refresh_token: str,
) -> str:
    """Create a session and store encrypted authentication tokens."""

    session_id = str(uuid4())
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=SESSION_DURATION_DAYS
    )

    supabase.table("user_sessions").insert({
        "id": session_id,
        "user_id": user_id,
        "access_token_encrypted": encrypt_token(access_token),
        "refresh_token_encrypted": encrypt_token(refresh_token),
        "expires_at": expires_at.isoformat(),
    }).execute()

    return session_id


def get_session(supabase: Client, session_id: str):
    """Retrieve an unexpired session and decrypt its tokens."""

    response = (
        supabase.table("user_sessions")
        .select("*")
        .eq("id", session_id)
        .gt("expires_at", datetime.now(timezone.utc).isoformat())
        .maybe_single()
        .execute()
    )

    if not response or not response.data:
        return None

    session = response.data

    session["access_token"] = decrypt_token(
        session["access_token_encrypted"]
    )
    session["refresh_token"] = decrypt_token(
        session["refresh_token_encrypted"]
    )

    return session


def update_tokens(
    supabase: Client,
    session_id: str,
    access_token: str,
    refresh_token: str,
):
    """Save newly issued tokens after Supabase refreshes a session."""

    supabase.table("user_sessions").update({
        "access_token_encrypted": encrypt_token(access_token),
        "refresh_token_encrypted": encrypt_token(refresh_token),
    }).eq("id", session_id).execute()


def delete_session(supabase: Client, session_id: str):
    """Delete a session when the user logs out or it becomes invalid."""

    supabase.table("user_sessions").delete().eq(
        "id", session_id
    ).execute()

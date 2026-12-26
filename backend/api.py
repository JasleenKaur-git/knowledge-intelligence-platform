
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from supabase import create_client

from backend.database import get_backend_supabase_client
from backend.sessions.manager import (
    create_session,
    get_session,
    update_tokens,
    delete_session,
)

load_dotenv()

app = FastAPI(
    title="Knowledge Intelligence Platform API",
    description="Backend API for the Knowledge Intelligence Platform.",
    version="1.0.0",
)

FRONTEND_ORIGIN = os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:8501",
)

COOKIE_NAME = "kip_session"
COOKIE_MAX_AGE = 7 * 24 * 60 * 60
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)


class LoginRequest(BaseModel):
    """Credentials submitted during login."""

    email: EmailStr
    password: str


@app.get("/")
def root():
    """Check whether the API is running."""

    return {"message": "Knowledge Intelligence Platform API is running."}


@app.post("/auth/login")
def login(data: LoginRequest, response: Response):
    """Authenticate a user and create a persistent application session."""

    try:
        # Authenticate the user with Supabase Auth.
        auth_client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_ANON_KEY"),
        )

        auth_response = auth_client.auth.sign_in_with_password({
            "email": str(data.email),
            "password": data.password,
        })

        if not auth_response.session or not auth_response.user:
            raise HTTPException(
                status_code=401,
                detail="Login failed.",
            )

        # Store encrypted tokens using the server-only Supabase client.
        backend_client = get_backend_supabase_client()

        session_id = create_session(
            backend_client,
            str(auth_response.user.id),
            auth_response.session.access_token,
            auth_response.session.refresh_token,
        )

        # The browser receives only the random session identifier.
        response.set_cookie(
            key=COOKIE_NAME,
            value=session_id,
            httponly=True,
            secure=COOKIE_SECURE,
            samesite="lax",
            max_age=COOKIE_MAX_AGE,
            path="/",
        )

        return {
            "authenticated": True,
            "user_id": str(auth_response.user.id),
            "email": auth_response.user.email,
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Login failed. Check your credentials.",
        )


@app.get("/auth/session")
def restore_session(request: Request):
    """Restore authentication using the browser's session cookie."""

    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="No active session.",
        )

    backend_client = get_backend_supabase_client()
    stored_session = get_session(backend_client, session_id)

    if not stored_session:
        raise HTTPException(
            status_code=401,
            detail="Session expired.",
        )

    try:
        # Restore the Supabase session; expired access tokens are refreshed.
        auth_client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_ANON_KEY"),
        )

        auth_response = auth_client.auth.set_session(
            stored_session["access_token"],
            stored_session["refresh_token"],
        )

        if not auth_response.session:
            raise ValueError("Supabase session could not be restored.")

        # Save tokens in case Supabase rotated them.
        update_tokens(
            backend_client,
            session_id,
            auth_response.session.access_token,
            auth_response.session.refresh_token,
        )

        return {
            "authenticated": True,
            "user_id": str(auth_response.user.id),
            "email": auth_response.user.email,
        }

    except Exception:
        delete_session(backend_client, session_id)
        raise HTTPException(
            status_code=401,
            detail="Session expired. Please log in again.",
        )


@app.delete("/auth/logout")
def logout(request: Request, response: Response):
    """Revoke the current Supabase session and clear the browser cookie."""

    session_id = request.cookies.get(COOKIE_NAME)

    if session_id:
        backend_client = get_backend_supabase_client()
        stored_session = get_session(backend_client, session_id)

        if stored_session:
            try:
                auth_client = create_client(
                    os.getenv("SUPABASE_URL"),
                    os.getenv("SUPABASE_ANON_KEY"),
                )

                auth_client.auth.set_session(
                    stored_session["access_token"],
                    stored_session["refresh_token"],
                )

                # Revoke only this login, not sessions on other devices.
                auth_client.auth.sign_out({"scope": "local"})

            except Exception:
                pass

        # Remove the application's session record.
        delete_session(backend_client, session_id)

    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
    )

    return {"message": "Logged out successfully."}

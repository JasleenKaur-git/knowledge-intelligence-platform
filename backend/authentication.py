from supabase import Client


def sign_up(
    supabase: Client,
    email: str,
    password: str
):
    """Register a new user with email and password."""

    return supabase.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "email_redirect_to": "http://localhost:8501"
        }
    })


def sign_in(
    supabase: Client,
    email: str,
    password: str
):
    """Authenticate an existing user."""

    return supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })


def sign_out(supabase: Client):
    """Sign out the currently authenticated user."""

    return supabase.auth.sign_out()


def request_password_reset(
    supabase: Client,
    email: str
):
    """Send a password reset email to the user."""

    return supabase.auth.reset_password_for_email(
        email,
        {
            "redirect_to": "http://localhost:8501"
        }
    )


def update_password(
    supabase: Client,
    new_password: str
):
    """Update the password of the authenticated user."""

    return supabase.auth.update_user({
        "password": new_password
    })
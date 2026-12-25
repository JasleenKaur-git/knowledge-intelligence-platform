import os

from dotenv import load_dotenv
from supabase import Client, create_client

# Load environment variables from the project's .env file.
load_dotenv()


def get_supabase_client() -> Client:
    """Create and return a Supabase client."""

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_ANON_KEY")

    if not supabase_url or not supabase_key:
        raise ValueError("Supabase credentials are missing.")

    return create_client(supabase_url, supabase_key)
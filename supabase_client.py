
import os
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
load_dotenv()

# Get Supabase credentials
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


# Create a new Supabase client
def create_supabase_client():

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials not found in .env")

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )


# Create an authenticated client for a specific user
def create_authenticated_client(access_token, refresh_token):

    client = create_supabase_client()

    client.auth.set_session(
        access_token,
        refresh_token
    )

    return client


# Refresh an expired access token
def refresh_user_session(refresh_token):

    client = create_supabase_client()

    response = client.auth.refresh_session(refresh_token)

    return response

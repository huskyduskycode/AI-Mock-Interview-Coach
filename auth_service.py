import os
from supabase_client import create_supabase_client


def signup_user(email, password):
    client = create_supabase_client()
    response = client.auth.sign_up({
        "email": email,
        "password": password
    })
    return response


def login_user(email, password):
    client = create_supabase_client()
    response = client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })
    return response


def reset_password(email):
    client = create_supabase_client()

    app_url = os.getenv(
        "APP_URL",
        "http://localhost:8501"
    )

    response = client.auth.reset_password_for_email(
        email,
        {
            "redirect_to": app_url
        }
    )

    return response
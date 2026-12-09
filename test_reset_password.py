
from supabase_client import supabase

email = input("Enter your registered email: ")

try:
    response = supabase.auth.reset_password_for_email(email)

    print("Password reset request sent!")
    print("Check your email for the reset link.")

except Exception as e:
    print("Password reset failed:", e)

from auth_service import signup_user

email = input("Enter your email: ")
password = input("Enter your password: ")

try:
    response = signup_user(email, password)

    print("Signup request successful!")
    print("User:", response.user)

except Exception as e:
    print("Signup failed:", e)

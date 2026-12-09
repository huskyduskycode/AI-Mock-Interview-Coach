
from auth_service import login_user

email = input("Enter your email: ")
password = input("Enter your password: ")

try:
    response = login_user(email, password)

    print("Login successful!")
    print("User:", response.user)

    if response.session:
        print("Session created successfully!")

except Exception as e:
    print("Login failed:", e)

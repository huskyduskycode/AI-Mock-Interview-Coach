
from groq import (
    RateLimitError,
    AuthenticationError,
    APIConnectionError,
    InternalServerError,
    APIStatusError
)


def get_api_error_message(error):

    if isinstance(error, RateLimitError):
        return (
            "Groq API limit reached. "
            "Please wait before trying again."
        )

    elif isinstance(error, AuthenticationError):
        return (
            "Groq API authentication failed. "
            "Please check the API configuration."
        )

    elif isinstance(error, APIConnectionError):
        return (
            "Unable to connect to Groq. "
            "Please check your internet connection."
        )

    elif isinstance(error, InternalServerError):
        return (
            "Groq server is temporarily unavailable. "
            "Please try again later."
        )

    elif isinstance(error, APIStatusError):
        return (
            f"Groq API request failed "
            f"(status code: {error.status_code})."
        )

    else:
        return "An unexpected API error occurred. Please try again."

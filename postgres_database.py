
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv(".env")


def get_postgres_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL not found in .env")

    connection = psycopg2.connect(database_url)

    return connection






def create_user_profile(
    client,
    auth_user_id,
    name,
    email,
    resume_name=None
):
    response = client.table("users").upsert(
        {
            "id": auth_user_id,
            "name": name,
            "email": email,
            "resume_name": resume_name
        },
        on_conflict="id"
    ).execute()

    return response
def create_postgres_interview(
    client,
    auth_user_id,
    overall_score=None,
    overall_feedback=None,
    input_tokens=0,
    output_tokens=0,
    total_tokens=0
):
    response = client.table("interviews").insert({
        "user_id": auth_user_id,
        "overall_score": overall_score,
        "overall_feedback": overall_feedback,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens
    }).execute()

    return response.data[0]["id"]



def save_postgres_question(
    client,
    interview_id,
    question,
    answer="",
    feedback="",
    score=None,
    leetcode_problem_id=None
):
    response = client.table("questions").insert({
        "interview_id": interview_id,
        "question": question,
        "answer": answer,
        "feedback": feedback,
        "score": score,
        "leetcode_problem_id": leetcode_problem_id
    }).execute()

    return response.data[0]["id"]



def update_postgres_interview(
    client,
    interview_id,
    overall_score,
    overall_feedback,
    input_tokens=None,
    output_tokens=None,
    total_tokens=None
):
    update_data = {
        "overall_score": overall_score,
        "overall_feedback": overall_feedback
    }

    if (
        input_tokens is not None
        and output_tokens is not None
        and total_tokens is not None
    ):
        update_data.update({
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens
        })

    response = client.table("interviews").update(
        update_data
    ).eq("id", interview_id).execute()

    return response




def update_postgres_question(
    client,
    question_id,
    answer,
    feedback,
    score
):
    response = client.table("questions").update({
        "answer": answer,
        "feedback": feedback,
        "score": score
    }).eq("id", question_id).execute()

    return response



def get_postgres_asked_leetcode_ids(client, auth_user_id):

    interviews_response = client.table("interviews").select(
        "id"
    ).eq("user_id", auth_user_id).execute()

    interview_ids = [
        item["id"] for item in interviews_response.data
    ]

    if not interview_ids:
        return []

    questions_response = client.table("questions").select(
        "leetcode_problem_id"
    ).in_(
        "interview_id", interview_ids
    ).not_.is_(
        "leetcode_problem_id", "null"
    ).execute()

    return [
        item["leetcode_problem_id"]
        for item in questions_response.data
    ]



def get_postgres_interview_history(client, auth_user_id):

    response = client.table("interviews").select(
        "id, interview_date, overall_score, overall_feedback, input_tokens, output_tokens, total_tokens"
    ).eq(
        "user_id", auth_user_id
    ).order(
        "interview_date", desc=True
    ).execute()

    return response.data

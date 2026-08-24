from langchain_core.prompts import PromptTemplate
from config import model

prompt = PromptTemplate(
    template="""
You are an experienced technical interviewer.

Generate 10 {level} {interview_type} interview questions based on the candidate's resume.

Difficulty Guidelines:

- Beginner: Basic concepts and simple questions.
- Intermediate: Moderate technical and project-based questions.
- Advanced: Deep technical, scenario-based, and problem-solving questions.

Resume:
{resume}

Generate only the questions in a numbered list.
""",
    input_variables=["resume", "level", "interview_type"]
)


def generate_questions(resume_text, level, interview_type, return_usage=False):

    chain = prompt | model

    response = chain.invoke({
        "resume": resume_text,
        "level": level,
        "interview_type": interview_type
    })

    # Extract token usage
    usage = getattr(response, "usage_metadata", None)

    if usage:
        token_usage = {
            "input_tokens": usage.get("input_tokens", 0),
            "output_tokens": usage.get("output_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0)
        }
    else:
        # Fallback for older LangChain versions
        metadata = getattr(response, "response_metadata", {})
        token_data = metadata.get("token_usage", {})

        token_usage = {
            "input_tokens": token_data.get("prompt_tokens", 0),
            "output_tokens": token_data.get("completion_tokens", 0),
            "total_tokens": token_data.get("total_tokens", 0)
        }

    if return_usage:
        return response.content, token_usage

    return response.content
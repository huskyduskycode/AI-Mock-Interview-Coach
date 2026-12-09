from langchain_core.prompts import PromptTemplate
from config import model


overall_feedback_prompt = PromptTemplate(
    template="""
You are an expert technical interviewer.

Evaluate the candidate based on the interview information below.

{interview}

Provide a concise and fair evaluation.

Follow this exact format:

Overall Score: x/10

Technical Knowledge: x/10

Communication Skills: x/10

Problem Solving: x/10

Confidence: x/10

Strengths:
- Maximum 3 short points

Weaknesses:
- Maximum 3 short points

Suggestions:
- Maximum 3 short points

Final Remark:
A short paragraph about interview readiness.

Rules:
- Give scores based on actual answers.
- Do not invent information.
- Keep feedback concise.
- Return all scores out of 10.
""",
    input_variables=["interview"]
)

def generate_overall_feedback(interview, return_usage=False):

    chain = overall_feedback_prompt | model

    response = chain.invoke({
        "interview": interview
    })

    # ---------------- TOKEN USAGE ----------------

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

    # ---------------- RETURN RESULT ----------------

    if return_usage:
        return response.content, token_usage

    return response.content
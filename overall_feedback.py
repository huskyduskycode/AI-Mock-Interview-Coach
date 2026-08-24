from langchain_core.prompts import PromptTemplate
from config import model


overall_feedback_prompt = PromptTemplate(
    template="""
You are a Senior Technical Interviewer.

Below is the complete interview.

Interview:
{interview}

Evaluate the candidate professionally.

Return ONLY in the following format.

Overall Score: x/10

Technical Knowledge: x/10

Communication Skills: x/10

Problem Solving: x/10

Confidence: x/10

Strengths:
- Point 1
- Point 2
- Point 3

Weaknesses:
- Point 1
- Point 2
- Point 3

Suggestions:
- Point 1
- Point 2
- Point 3

Final Remark:
One short paragraph describing whether the candidate is interview ready.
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
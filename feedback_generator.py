from langchain_core.prompts import PromptTemplate
from config import model


feedback_prompt = PromptTemplate(
    template="""
You are an experienced technical interviewer.

Evaluate the candidate's answer.

Question:
{question}

Answer:
{answer}

Give your response in the following format:

Score: x/10

Strengths:

- ...

Weaknesses:

- ...

Suggestions:

- ...
""",
    input_variables=["question", "answer"]
)


def evaluate_answer(question, answer, return_usage=False):

    chain = feedback_prompt | model

    response = chain.invoke({
        "question": question,
        "answer": answer
    })

    # Get token usage
    usage = getattr(response, "usage_metadata", None)

    if usage:

        token_usage = {
            "input_tokens": usage.get("input_tokens", 0),
            "output_tokens": usage.get("output_tokens", 0),
            "total_tokens": usage.get("total_tokens", 0)
        }

    else:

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
from feedback_generator import evaluate_answer

question = "What is Python?"

answer = """
Python is a programming language.
It is easy to learn.
"""

feedback = evaluate_answer(question, answer)

print(feedback)
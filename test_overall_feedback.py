from overall_feedback import generate_overall_feedback

interview = """
Question:
What is Python?

Answer:
Python is a programming language.

Question:
Explain Machine Learning.

Answer:
Machine Learning is a subset of Artificial Intelligence that learns patterns from data.
"""

feedback = generate_overall_feedback(interview)

print(feedback)
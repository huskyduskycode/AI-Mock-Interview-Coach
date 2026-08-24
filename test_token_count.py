from question_generator import generate_questions


resume = """
I am a Computer Science student.
I have knowledge of Python, Machine Learning,
Deep Learning and SQL.
I have worked on an AI Mock Interview project.
"""


questions, token_usage = generate_questions(
    resume_text=resume,
    level="Beginner",
    interview_type="Technical",
    return_usage=True
)


print("=" * 50)
print("GENERATED QUESTIONS")
print("=" * 50)

print(questions)


print("\n" + "=" * 50)
print("TOKEN USAGE")
print("=" * 50)

print("Input Tokens  :", token_usage["input_tokens"])
print("Output Tokens :", token_usage["output_tokens"])
print("Total Tokens  :", token_usage["total_tokens"])
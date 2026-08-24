from question_generator import generate_questions
from utils.resume_parser import extract_text_from_pdf
from feedback_generator import evaluate_answer


# Load Resume
resume = extract_text_from_pdf("uploaded_files/resume.pdf")

# Generate Questions
questions = generate_questions(resume)

# Convert AI response into a list
question_list = questions.split("\n")


print("=" * 50)
print("WELCOME TO AI MOCK INTERVIEW")
print("=" * 50)


answers = []


for question in question_list:

    if question.strip() == "":
        continue

    print("\n" + question)

    answer = input("Your Answer: ")

    # AI evaluates the answer
    feedback = evaluate_answer(question, answer)

    print("\n" + "=" * 50)
    print("AI FEEDBACK")
    print("=" * 50)

    print(feedback)

    answers.append({
        "question": question,
        "answer": answer,
        "feedback": feedback
    })


print("\nInterview Completed!")

print("\nINTERVIEW SUMMARY")


for i, item in enumerate(answers, start=1):

    print("\n" + "=" * 60)
    print(f"Question {i}")
    print("=" * 60)

    print("Question:")
    print(item["question"])

    print("\nYour Answer:")
    print(item["answer"])

    print("\nAI Feedback:")
    print(item["feedback"])
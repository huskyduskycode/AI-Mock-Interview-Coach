from question_generator import generate_questions
from utils.resume_parser import extract_text_from_pdf

resume = extract_text_from_pdf("uploaded_files/resume.pdf")

questions = generate_questions(resume)

print(questions)
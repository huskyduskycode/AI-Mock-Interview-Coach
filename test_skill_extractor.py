from utils.resume_parser import extract_text_from_pdf
from utils.skill_extractor import extract_skills


resume_text = extract_text_from_pdf(
    "uploaded_files/resume.pdf"
)

skills = extract_skills(resume_text)

print("\nExtracted Skills:")
print(skills)
import utils.resume_parser as rp

print("Module imported successfully!")

resume_path = "uploaded_files/resume.pdf"

text = rp.extract_text_from_pdf(resume_path)

print("Length of extracted text:", len(text))

print("------TEXT START------")
print(repr(text))
print("------TEXT END------")
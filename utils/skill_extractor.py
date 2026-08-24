from langchain_core.prompts import PromptTemplate
from config import model


skill_prompt = PromptTemplate(
    template="""
You are a technical resume analyzer.

Analyze the following resume and extract the candidate's
technical skills and project technologies.

Return ONLY valid JSON in this format:

{{
    "skills": [
        "skill 1",
        "skill 2",
        "skill 3"
    ]
}}

Do not include soft skills.

Resume:
{resume}
""",
    input_variables=["resume"]
)


def extract_skills(resume_text):

    chain = skill_prompt | model

    response = chain.invoke({
        "resume": resume_text
    })

    return response.content
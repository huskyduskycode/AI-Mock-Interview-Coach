from utils.interview_question_builder import (
    build_leetcode_questions
)

from utils.skill_topic_mapper import (
    map_skills_to_topics
)

from database import (
    get_asked_leetcode_ids
)


user_id = 15

skills = [
    "Python",
    "SQL",
    "MySQL",
    "Data Science",
    "Machine Learning"
]

level = "Intermediate"


already_asked = get_asked_leetcode_ids(
    user_id
)


questions = build_leetcode_questions(
    skills,
    level,
    number_of_questions=4,
    excluded_problem_ids=already_asked
)


print("Already Asked:")
print(already_asked)

print("\nSelected LeetCode Questions:")

for i, question in enumerate(
    questions,
    start=1
):

    print("\nQuestion", i)
    print("Title:", question["title"])
    print("Problem ID:", question["problem_id"])
    print("Difficulty:", question["difficulty"])
    print("Topics:", question["topics"])
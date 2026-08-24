from utils.interview_question_selector import (
    select_leetcode_question
)

from utils.skill_topic_mapper import (
    map_skills_to_topics
)

from database import (
    get_asked_leetcode_ids
)


# -----------------------------
# Candidate
# -----------------------------

user_id = 15

skills = [
    "Python",
    "SQL",
    "MySQL",
    "Data Science",
    "Machine Learning"
]

level = "Intermediate"


# -----------------------------
# Get previous LeetCode IDs
# -----------------------------

already_asked = get_asked_leetcode_ids(
    user_id
)

print("Already Asked IDs:")
print(already_asked)


# -----------------------------
# Map skills
# -----------------------------

topics = map_skills_to_topics(
    skills
)

print("\nCandidate Topics:")
print(topics)


# -----------------------------
# Select question
# -----------------------------

question = select_leetcode_question(
    skills,
    level,
    excluded_problem_ids=already_asked
)


# -----------------------------
# Display
# -----------------------------

print("\nSelected Question:")

if question:

    print("Title:", question["title"])
    print("Problem ID:", question["problem_id"])
    print("Difficulty:", question["difficulty"])
    print("Topics:", question["topics"])

else:

    print("No question found.")
from utils.skill_topic_mapper import map_skills_to_topics


skills = [
    "Python",
    "SQL",
    "MySQL",
    "Data Science",
    "Machine Learning"
]

topics = map_skills_to_topics(skills)

print("Resume Skills:")
print(skills)

print("\nMapped LeetCode Topics:")
print(topics)

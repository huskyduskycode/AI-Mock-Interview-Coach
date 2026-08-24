from utils.leetcode import (
    load_leetcode_questions,
    get_questions_by_difficulty,
    get_questions_by_topic,
    get_random_question,
    get_difficulty_for_level,
    format_question,
    get_questions_by_difficulty_and_topic
)


# ---------------------------------
# Load real LeetCode question bank
# ---------------------------------

questions = load_leetcode_questions()

print("Total questions:", len(questions))


# ---------------------------------
# Difficulty counts
# ---------------------------------

easy = get_questions_by_difficulty("Easy")
medium = get_questions_by_difficulty("Medium")
hard = get_questions_by_difficulty("Hard")

print("Easy:", len(easy))
print("Medium:", len(medium))
print("Hard:", len(hard))


# ---------------------------------
# Topic test
# ---------------------------------

array_questions = get_questions_by_topic("Array")

print("Array questions:", len(array_questions))


# ---------------------------------
# Random Easy question
# ---------------------------------

question = get_random_question("Easy")

print("\nRandom Easy Question:")

print("Title:", question["title"])
print("Difficulty:", question["difficulty"])
print("Topics:", question["topics"])


# ---------------------------------
# Formatted question
# ---------------------------------

formatted = format_question(question)

print("\nFormatted Question:")

print("Problem ID:", formatted["problem_id"])
print("Title:", formatted["title"])
print("Difficulty:", formatted["difficulty"])
print("Topics:", formatted["topics"])
print("Description:", formatted["description"][:200])


# ---------------------------------
# Interview level test
# ---------------------------------

level = "Intermediate"

difficulty = get_difficulty_for_level(level)

print("\nInterview Level:", level)
print("Mapped Difficulty:", difficulty)

selected = get_random_question(difficulty)

print("Selected Problem:", selected["title"])

level = "Advanced"

difficulty = get_difficulty_for_level(level)

print("\nInterview Level:", level)
print("Mapped Difficulty:", difficulty)

selected = get_random_question(difficulty)

print("Selected Hard Problem:", selected["title"])
print("Topics:", selected["topics"])

# ---------------------------------
# Difficulty + Topic test
# ---------------------------------

filtered = get_questions_by_difficulty_and_topic(
    "Medium",
    "Array"
)

print("\nMedium + Array questions:", len(filtered))

if filtered:
    print("\nFirst matching question:")

    print("Title:", filtered[0]["title"])
    print("Difficulty:", filtered[0]["difficulty"])
    print("Topics:", filtered[0]["topics"])



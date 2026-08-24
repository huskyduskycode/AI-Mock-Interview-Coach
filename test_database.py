from database import (
    create_tables,
    save_interview,
    save_question,
    get_asked_leetcode_ids
)


# Make sure tables exist
create_tables()

# Use your existing user
user_id = 15

# Create a temporary test interview
interview_id = save_interview(
    user_id,
    "",
    ""
)

print("Test Interview ID:", interview_id)


# Save a fake LeetCode question
save_question(
    interview_id,
    "Two Sum",
    "",
    "",
    "",
    leetcode_problem_id="1"
)


# Check previously asked LeetCode IDs
ids = get_asked_leetcode_ids(user_id)

print("\nPreviously asked LeetCode IDs:")
print(ids)
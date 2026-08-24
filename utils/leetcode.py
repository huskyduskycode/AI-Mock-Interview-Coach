import json
import random


DATASET_PATH = "data/merged_problems.json"


def load_leetcode_questions():
    """Load all real LeetCode problems."""

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Real dataset structure:
    # {
    #     "questions": [...]
    # }

    questions = data["questions"]

    return questions


def get_questions_by_difficulty(difficulty):
    """Return questions matching the given difficulty."""

    questions = load_leetcode_questions()

    return [
        question
        for question in questions
        if question.get("difficulty", "").lower()
        == difficulty.lower()
    ]


def get_questions_by_topic(topic):
    """Return questions matching a topic."""

    questions = load_leetcode_questions()

    results = []

    for question in questions:

        topics = question.get("topics", [])

        for current_topic in topics:

            if topic.lower() in current_topic.lower():
                results.append(question)
                break

    return results


def get_random_question(difficulty):
    """Select one random question of a given difficulty."""

    questions = get_questions_by_difficulty(difficulty)

    if not questions:
        return None

    return random.choice(questions)


def get_difficulty_for_level(level):
    """Convert interview level to LeetCode difficulty."""

    mapping = {
        "Beginner": "Easy",
        "Intermediate": "Medium",
        "Advanced": "Hard"
    }

    return mapping.get(level, "Easy")


def format_question(question):
    """Return only the fields required by our interview system."""

    return {
        "problem_id": question.get("problem_id", ""),
        "title": question.get("title", ""),
        "difficulty": question.get("difficulty", ""),
        "topics": question.get("topics", []),
        "description": question.get("description", ""),
        "examples": question.get("examples", []),
        "constraints": question.get("constraints", []),
        "hints": question.get("hints", []),
        "code_snippets": question.get("code_snippets", {}),
        "problem_slug": question.get("problem_slug", "")
    }


def get_questions_by_difficulty_and_topic(
    difficulty,
    topic
):
    """
    Return LeetCode questions matching
    both difficulty and topic.
    """

    questions = load_leetcode_questions()

    results = []

    for question in questions:

        question_difficulty = question.get(
            "difficulty", ""
        )

        topics = question.get(
            "topics", []
        )

        # Check difficulty
        if question_difficulty.lower() != difficulty.lower():
            continue

        # Check topic
        topic_found = any(
            topic.lower() in current_topic.lower()
            for current_topic in topics
        )

        if topic_found:
            results.append(question)

    return results
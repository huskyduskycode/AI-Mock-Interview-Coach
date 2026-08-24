import random

from utils.leetcode import (
    get_questions_by_difficulty,
    get_difficulty_for_level
)

from utils.skill_topic_mapper import (
    map_skills_to_topics
)


def calculate_relevance_score(question, candidate_topics):
    """
    Calculate how relevant a LeetCode question is
    to the candidate's topics.
    """

    question_topics = question.get("topics", [])

    score = 0
    matched_topics = []

    for candidate_topic in candidate_topics:

        for question_topic in question_topics:

            if candidate_topic.lower() == question_topic.lower():

                score += 1
                matched_topics.append(question_topic)

                break

    return score, matched_topics


def select_leetcode_question(
    skills,
    level,
    excluded_problem_ids=None
):
    """
    Select the most relevant LeetCode question
    based on candidate skills and interview level.

    Previously asked problems are excluded.
    """

    if excluded_problem_ids is None:
        excluded_problem_ids = set()

    # -----------------------------
    # 1. Get LeetCode difficulty
    # -----------------------------

    difficulty = get_difficulty_for_level(level)

    # -----------------------------
    # 2. Convert skills to topics
    # -----------------------------

    candidate_topics = map_skills_to_topics(skills)

    # -----------------------------
    # 3. Get questions of difficulty
    # -----------------------------

    questions = get_questions_by_difficulty(
        difficulty
    )

    if not questions:
        return None

    # -----------------------------
    # 4. Score every question
    # -----------------------------

    scored_questions = []

    for question in questions:

        problem_id = str(
            question.get("problem_id", "")
        )

        # Skip previously asked problems
        if problem_id in excluded_problem_ids:
            continue

        score, matched_topics = calculate_relevance_score(
            question,
            candidate_topics
        )

        if score > 0:

            scored_questions.append({
                "question": question,
                "score": score,
                "matched_topics": matched_topics
            })

    # -----------------------------
    # 5. Select highest relevance
    # -----------------------------

    if scored_questions:

        highest_score = max(
            item["score"]
            for item in scored_questions
        )

        best_questions = [
            item
            for item in scored_questions
            if item["score"] == highest_score
        ]

        # Random only among equally relevant questions
        selected = random.choice(
            best_questions
        )

        return selected["question"]

    # -----------------------------
    # 6. Fallback
    # -----------------------------

    # If no topic matches, select a question
    # of the correct difficulty that has not
    # been asked before.

    available_questions = [
        question
        for question in questions
        if str(
            question.get("problem_id", "")
        ) not in excluded_problem_ids
    ]

    if available_questions:

        return random.choice(
            available_questions
        )

    return None
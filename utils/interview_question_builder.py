from utils.interview_question_selector import (
    select_leetcode_question
)


def build_leetcode_questions(
    skills,
    level,
    number_of_questions,
    excluded_problem_ids=None
):
    """
    Select multiple unique LeetCode questions.

    Previously asked questions are excluded.
    Questions selected during this interview
    are also excluded from later selections.
    """

    if excluded_problem_ids is None:
        excluded_problem_ids = set()

    # Make a copy so we don't accidentally
    # modify the original set.
    excluded_ids = set(
        str(problem_id)
        for problem_id in excluded_problem_ids
    )

    selected_questions = []

    for _ in range(number_of_questions):

        question = select_leetcode_question(
            skills,
            level,
            excluded_problem_ids=excluded_ids
        )

        if question is None:
            break

        problem_id = str(
            question.get("problem_id", "")
        )

        # Extra safety check
        if problem_id in excluded_ids:
            continue

        selected_questions.append(question)

        # Prevent this question from being
        # selected again in this interview.
        excluded_ids.add(problem_id)

    return selected_questions
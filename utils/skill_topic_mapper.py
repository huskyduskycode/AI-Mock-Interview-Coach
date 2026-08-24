# Mapping resume skills to LeetCode topics

SKILL_TO_LEETCODE_TOPICS = {

    # Programming / DSA
    "python": [
        "Array",
        "String",
        "Hash Table"
    ],

    "java": [
        "Array",
        "String",
        "Hash Table"
    ],

    "c++": [
        "Array",
        "String",
        "Hash Table"
    ],

    # Data Structures
    "data structures": [
        "Array",
        "Linked List",
        "Stack",
        "Queue",
        "Hash Table",
        "Tree",
        "Graph"
    ],

    "algorithms": [
        "Array",
        "Sorting",
        "Binary Search",
        "Two Pointers",
        "Dynamic Programming",
        "Greedy",
        "Graph"
    ],

    "dsa": [
        "Array",
        "Hash Table",
        "Linked List",
        "Stack",
        "Queue",
        "Tree",
        "Graph",
        "Dynamic Programming"
    ],

    # Database
    "sql": [
        "Database"
    ],

    "mysql": [
        "Database"
    ],

    "mongodb": [
        "Database"
    ],

    # Machine Learning / AI
    # These do not have direct LeetCode topics,
    # but some general programming topics are relevant.

    "machine learning": [
        "Array",
        "Math"
    ],

    "deep learning": [
        "Array",
        "Math"
    ],

    "data science": [
        "Array",
        "Math",
        "Database"
    ],

    # NLP
    "natural language processing (nlp)": [
        "String",
        "Hash Table"
    ],

    "nlp": [
        "String",
        "Hash Table"
    ]
}


def map_skills_to_topics(skills):
    """
    Convert resume skills into LeetCode topics.

    Parameters:
        skills: list of skills extracted from resume

    Returns:
        list of unique LeetCode topics
    """

    topics = []

    for skill in skills:

        skill_key = skill.strip().lower()

        if skill_key in SKILL_TO_LEETCODE_TOPICS:

            for topic in SKILL_TO_LEETCODE_TOPICS[skill_key]:

                if topic not in topics:
                    topics.append(topic)

    return topics
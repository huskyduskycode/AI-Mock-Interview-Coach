import ast
import re

from utils.code_runner import run_python_code


def extract_examples(question):
    """
    Extract input/output examples from a LeetCode question.
    """

    examples = question.get("examples", [])

    test_cases = []

    for example in examples:

        text = example.get("example_text", "")

        input_match = re.search(
            r"Input:\s*(.*?)(?:\n|$)",
            text
        )

        output_match = re.search(
            r"Output:\s*(.*?)(?:\n|$)",
            text
        )

        if input_match and output_match:

            test_cases.append({
                "input": input_match.group(1).strip(),
                "expected": output_match.group(1).strip()
            })

    return test_cases
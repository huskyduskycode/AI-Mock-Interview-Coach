def run_two_sum_test(candidate_code):
    """
    Test a candidate's Two Sum solution.
    """

    test_cases = [
        {
            "nums": [2, 7, 11, 15],
            "target": 9,
            "expected": [0, 1]
        },
        {
            "nums": [3, 2, 4],
            "target": 6,
            "expected": [1, 2]
        },
        {
            "nums": [3, 3],
            "target": 6,
            "expected": [0, 1]
        }
    ]

    namespace = {}

    try:
        # Execute candidate's function definition
        exec(candidate_code, namespace)

        if "twoSum" not in namespace:
            return {
                "success": False,
                "message": "Function twoSum() was not found."
            }

        solution = namespace["twoSum"]

        results = []

        for test in test_cases:

            actual = solution(
                test["nums"],
                test["target"]
            )

            passed = actual == test["expected"]

            results.append({
                "input": {
                    "nums": test["nums"],
                    "target": test["target"]
                },
                "expected": test["expected"],
                "actual": actual,
                "passed": passed
            })

        passed_count = sum(
            result["passed"]
            for result in results
        )

        return {
            "success": True,
            "passed": passed_count,
            "total": len(test_cases),
            "results": results
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }
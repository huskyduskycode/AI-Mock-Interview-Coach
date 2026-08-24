from utils.leetcode_test_runner import run_two_sum_test


candidate_code = """
def twoSum(nums, target):

    lookup = {}

    for i, num in enumerate(nums):

        complement = target - num

        if complement in lookup:
            return [lookup[complement], i]

        lookup[num] = i
"""


result = run_two_sum_test(candidate_code)

print(result)
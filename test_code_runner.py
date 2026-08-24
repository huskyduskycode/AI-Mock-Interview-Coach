from utils.code_runner import run_python_code


code = """
print("Hello from LeetCode")
"""

result = run_python_code(code)

print("Success:", result["success"])
print("Output:", result["output"])
print("Error:", result["error"])
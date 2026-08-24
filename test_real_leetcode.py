import json

FILE_PATH = "data/merged_problems.json"

with open(FILE_PATH, "r", encoding="utf-8") as file:
    data = json.load(file)

print("Data type:", type(data))

if isinstance(data, list):
    print("Total problems:", len(data))

    print("\nFirst problem:")
    print(data[0])

elif isinstance(data, dict):
    print("Top-level keys:")
    print(data.keys())

    print("\nFirst part of data:")
    print(list(data.items())[:1])
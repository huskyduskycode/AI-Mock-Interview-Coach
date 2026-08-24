import json

with open("data/merged_problems.json", "r", encoding="utf-8") as file:
    data = json.load(file)

print("Top-level type:", type(data))

if isinstance(data, dict):

    print("\nTop-level keys:")
    print(list(data.keys())[:20])

    for key, value in data.items():

        print("\nKEY:", key)
        print("VALUE TYPE:", type(value))

        if isinstance(value, dict):
            print("Number of items:", len(value))

            first_key = next(iter(value))
            print("First item key:", first_key)
            print("First item type:", type(value[first_key]))
            print("First item:")
            print(value[first_key])

        elif isinstance(value, list):
            print("Number of items:", len(value))

            if len(value) > 0:
                print("First item:")
                print(value[0])

elif isinstance(data, list):

    print("\nNumber of problems:", len(data))

    if data:
        print("\nFirst problem:")
        print(data[0])
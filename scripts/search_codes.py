import json

# Load the JSON CodeSystem
with open("../output/CodeSystem-NAMASTE.json", "r", encoding="utf-8") as f:
    codesystem = json.load(f)

concepts = codesystem.get("concept", [])

# Simple command-line search
while True:
    query = input("\nEnter code or term to search (or 'exit' to quit): ").strip()
    if query.lower() == "exit":
        break

    results = []
    for c in concepts:
        if query.lower() in c["code"].lower() or query.lower() in c["display"].lower():
            results.append(c)

    if not results:
        print("No results found!")
    else:
        for r in results:
            print(f"{r['code']}: {r['display']} - {r.get('definition','')}")

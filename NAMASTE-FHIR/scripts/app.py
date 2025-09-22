from flask import Flask, render_template, request, jsonify
import json
import os
import re
from fhir_utils import generate_codesystem_from_csv

# Paths
CODESYSTEM_FILE = os.path.join(os.path.dirname(__file__), "../output/CodeSystem-NAMASTE.json")
MAPPED_FILE = os.path.join(os.path.dirname(__file__), "../output/mapped_codes.json")

# Load NAMASTE codes
with open(CODESYSTEM_FILE, "r", encoding="utf-8") as f:
    codesystem = json.load(f)
concepts = codesystem.get("concept", [])

# Load NAMASTE ----->ICD11 mappings
with open(MAPPED_FILE, "r", encoding="utf-8") as f:
    mapped_codes = json.load(f)

# Extract unique systems
systems = sorted(list({c["designation"][0]["value"] for c in concepts if c.get("designation")}))

app = Flask(__name__)

RESULTS_PER_PAGE = 50

# Highlight function
def highlight(text, query):
    if not query or not text:
        return text
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    return pattern.sub(lambda m: f"<mark>{m.group(0)}</mark>", text)

@app.route("/", methods=["GET", "POST"])
def index():
    query = ""
    selected_system = "All"
    page = int(request.args.get("page", 1))
    results = []

    if request.method == "POST":
        query = request.form.get("query", "").strip().lower()
        selected_system = request.form.get("system", "All")
        page = 1

    # Filter NAMASTE concepts
    for c in concepts:
        code = c["code"].lower()
        term = c["display"].lower()
        system_name = c.get("designation", [{}])[0].get("value", "")

        if ((query in code or query in term) and
            (selected_system == "All" or selected_system == system_name)):

            # Find mapped ICD11 codes
            mapping = next((m for m in mapped_codes if m["namaste_code"] == c["code"]), None)
            results.append({
                "code": highlight(c["code"], query),
                "display": highlight(c["display"], query),
                "definition": highlight(c.get("definition", ""), query),
                "icd11_mms": mapping["icd11_mms"] if mapping else [],
                "icd11_tm2": mapping["icd11_tm2"] if mapping else []
            })

    # Pagination
    total_pages = (len(results) + RESULTS_PER_PAGE - 1) // RESULTS_PER_PAGE
    start = (page - 1) * RESULTS_PER_PAGE
    end = start + RESULTS_PER_PAGE
    page_results = results[start:end]

    return render_template(
        "index.html",
        results=page_results,
        query=query,
        systems=systems,
        selected_system=selected_system,
        page=page,
        total_pages=total_pages
    )

# FHIR endpoint
@app.route("/codesystem/<system_name>", methods=["GET"])
def get_codesystem(system_name):
    """Return FHIR CodeSystem JSON for a given NAMASTE system"""
    data_dir = os.path.join(os.path.dirname(__file__), "../data")
    files = os.listdir(data_dir)
    match_file = next((f for f in files if system_name.lower() in f.lower()), None)

    if not match_file:
        return jsonify({"error": f"No file found for {system_name}"}), 404

    filepath = os.path.join(data_dir, match_file)
    codesystem = generate_codesystem_from_csv(filepath, system_name)
    return jsonify(codesystem)

if __name__ == "__main__":
    app.run(debug=True)

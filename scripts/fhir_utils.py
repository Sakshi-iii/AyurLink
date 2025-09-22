import pandas as pd
import os
import json
from datetime import datetime

def generate_codesystem_from_csv(filepath, system_name, version="1.0.0"):
    """Generate FHIR CodeSystem resource from a CSV/XLS file"""
    df = pd.read_excel(filepath) if filepath.endswith(".xls") else pd.read_csv(filepath)

    # Normalize columns
    df.columns = [c.strip().lower() for c in df.columns]

    # Expected: code, term, definition
    code_col = next((c for c in df.columns if "code" in c), None)
    term_col = next((c for c in df.columns if "term" in c or "name" in c), None)
    def_col = next((c for c in df.columns if "definition" in c or "desc" in c), None)

    if not code_col or not term_col:
        raise ValueError("CSV/XLS must have at least 'code' and 'term' columns")

    concepts = []
    for _, row in df.iterrows():
        concepts.append({
            "code": str(row[code_col]),
            "display": str(row[term_col]),
            "definition": str(row[def_col]) if def_col and not pd.isna(row[def_col]) else None
        })

    codesystem = {
        "resourceType": "CodeSystem",
        "id": f"namaste-{system_name.lower().replace(' ', '-')}",
        "url": f"http://namaste-fhir.org/codesystem/{system_name.lower()}",
        "version": version,
        "name": f"{system_name.replace(' ', '')}CodeSystem",
        "status": "active",
        "content": "complete",
        "date": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "concept": concepts
    }

    return codesystem

def save_codesystem(codesystem, output_dir="../output"):
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"CodeSystem-{codesystem['id']}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(codesystem, f, indent=2, ensure_ascii=False)
    return filepath

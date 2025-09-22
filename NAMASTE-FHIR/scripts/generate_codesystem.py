import pandas as pd
import json
from datetime import datetime
import os

DATA_FOLDER = "../data/"
OUTPUT_FILE = "../output/CodeSystem-NAMASTE.json"

SYSTEM_URL = "https://namaste.ayush.gov.in/fhir/CodeSystem/NAMASTE"
VERSION = "2025-09-15"

def read_excel_files():
    print("Looking inside:", os.path.abspath(DATA_FOLDER))
    print("Files found:", os.listdir(DATA_FOLDER))

    files = [f for f in os.listdir(DATA_FOLDER) if f.endswith((".xlsx", ".xls"))]  # ✅ fix here
    dfs = {}
    for f in files:
        path = os.path.join(DATA_FOLDER, f)
        system_name = f.replace("NATIONAL ", "").replace(" MORBIDITY CODES.xls", "").replace(" MORBIDITY CODES.xlsx","")
        df = pd.read_excel(path, dtype=str).fillna("")
        print(f"\n🔎 Columns in {f}: {list(df.columns)}")
        print(df.head(3))   # show first 3 rows
        dfs[system_name] = df
    return dfs


def normalize_and_build(dfs):
    concepts = []
    seen = set()
    for system_name, df in dfs.items():
        for _, row in df.iterrows():
            # Determine code column
            code = str(row.get("NAMC_CODE") or row.get("NUMC_CODE") or "").strip()
            # Determine term column
            term = str(row.get("NAMC_term") or row.get("NAMC_TERM") or row.get("NUMC_TERM") or row.get("Arabic_term") or "").strip()
            # Determine definition column (prefer short_definition first)
            definition = str(row.get("Short_definition") or row.get("Long_definition") or "").strip()
            
            if not code or not term:
                continue
            uid = f"{system_name}-{code}"
            if uid in seen:
                continue
            seen.add(uid)
            concept = {
                "code": code,
                "display": term,
                "definition": definition,
                "designation": [
                    {"language": "en", "value": system_name}
                ]
            }
            concepts.append(concept)
    return concepts


def build_codesystem(concepts):
    return {
        "resourceType": "CodeSystem",
        "id": "NAMASTE",
        "url": SYSTEM_URL,
        "version": VERSION,
        "name": "NAMASTE",
        "title": "NAMASTE Morbidity Codes",
        "status": "active",
        "content": "complete",
        "description": "Morbidity codes from Ayurveda, Siddha, Unani via NAMASTE portal",
        "count": len(concepts),
        "concept": concepts,
        "date": datetime.utcnow().isoformat() + "Z"
    }

if __name__ == "__main__":
    dfs = read_excel_files()
    concepts = normalize_and_build(dfs)
    cs = build_codesystem(concepts)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(cs, f, indent=2, ensure_ascii=False)
    print(f"✅ Generated {OUTPUT_FILE} with {cs['count']} concepts")

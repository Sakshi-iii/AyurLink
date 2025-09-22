# scripts/mapping_utils.py
import csv
import os
from icd_api import search_icd

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "../output/mappings.csv")

def map_namaste_to_icd(namaste_concepts, limit=5):
    """
    For each NAMASTE code/term, try to find matching ICD-11 & TM2 entries.
    """
    mappings = []

    for c in namaste_concepts:
        term = c.get("display", "")
        code = c.get("code", "")

        if not term:
            continue

        print(f"Mapping NAMASTE '{term}' ...")

        # Search in ICD Biomedicine
        icd_results = search_icd(term, linearization="mms")
        icd_matches = icd_results.get("destinationEntities", [])[:limit]

        # Search in TM2
        tm2_results = search_icd(term, linearization="tm2")
        tm2_matches = tm2_results.get("destinationEntities", [])[:limit]

        mappings.append({
            "NAMASTE_CODE": code,
            "NAMASTE_TERM": term,
            "ICD_BIOMEDICINE": [m.get("title", {}).get("@value", "") for m in icd_matches],
            "ICD_TM2": [m.get("title", {}).get("@value", "") for m in tm2_matches],
        })

    return mappings

def save_mappings_to_csv(mappings):
    """Save the mappings to output/mappings.csv"""
    if not mappings:
        print("No mappings to save.")
        return

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    keys = mappings[0].keys()

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(mappings)

    print(f"Mappings saved to {OUTPUT_FILE}")

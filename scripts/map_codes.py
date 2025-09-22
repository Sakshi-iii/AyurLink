import os
import json
from tqdm import tqdm
from icd_api import search_icd
from concurrent.futures import ThreadPoolExecutor

# Paths
CODESYSTEM_FILE = os.path.join(os.path.dirname(__file__), "../output/CodeSystem-NAMASTE.json")
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "../output/mapped_codes.json")

# Load NAMASTE codes
try:
    with open(CODESYSTEM_FILE, "r", encoding="utf-8") as f:
        codesystem = json.load(f)
    concepts = codesystem.get("concept", [])
except FileNotFoundError:
    print(f"Error: {CODESYSTEM_FILE} not found. Please run `generate_codesystem.py` first.")
    exit()

# Function to be run by each worker thread
def map_single_concept(c):
    """Fetches ICD-11 codes for a single NAMASTE concept."""
    namaste_code = c["code"]
    namaste_term = c["display"]
    
    icd11_mms = search_icd(namaste_term, "mms")
    icd11_tm2 = search_icd(namaste_term, "tm2")

    return {
        "namaste_code": namaste_code,
        "namaste_term": namaste_term,
        "icd11_mms": [{"id": i.get("id"), "title": i.get("title")} for i in icd11_mms],
        "icd11_tm2": [{"id": i.get("id"), "title": i.get("title")} for i in icd11_tm2]
    }

print(f"Mapping {len(concepts)} NAMASTE concepts to ICD-11 using a thread pool...")

# Use ThreadPoolExecutor to make API calls concurrently.
with ThreadPoolExecutor(max_workers=20) as executor:
    mapped_codes = list(tqdm(executor.map(map_single_concept, concepts), total=len(concepts), desc="Mapping NAMASTE"))

# Save mapping results
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(mapped_codes, f, ensure_ascii=False, indent=2)

print(f"Mapping complete! Results saved to {OUTPUT_FILE}")
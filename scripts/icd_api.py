import requests
import urllib.parse
import time
from get_token import get_icd_token
ICD_BEARER_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYmYiOjE3NTgxOTA1NTYsImV4cCI6MTc1ODE5NDE1NiwiaXNzIjoiaHR0cHM6Ly9pY2RhY2Nlc3NtYW5hZ2VtZW50Lndoby5pbnQiLCJhdWQiOlsiaHR0cHM6Ly9pY2RhY2Nlc3NtYW5hZ2VtZW50Lndoby5pbnQvcmVzb3VyY2VzIiwiaWNkYXBpIl0sImNsaWVudF9pZCI6ImE3NzQ1NTAyLTEyZDYtNDRkMC05ODlhLTI2YWVhZDNkOWU5Yl9hMjkyNWMwNi1lZjkxLTQ5ZDgtOWFiYy1iYjRhZmI4ZDBhNTUiLCJzY29wZSI6WyJpY2RhcGlfYWNjZXNzIl19.ZpkFr5Pnvx2Fa8f2x3Cw4mfGj7R6R3F9kFA191Io7VurDmKzlsgnfuym_Rb9Q5sXhN3tT_-wRzFzgCBI7thH4RqoVXQrQ5VqZAnc33R-CHCIesLQhL19CQATGljpZjSZiCpYsjCFXwxto6KOX666M6POS4lF83CrfcZFO5A5kiDMoGXQupCo2veonrCyRh0Zfk3Ad7k6HMl0pe8QsPjoB0lOeXMdF4zkOMQ6hW01O-zBDZ7MDLCtn0RCpUzV_EKpywSqE8B0U5Q5-ADD0iLciCGl-r_Oz-mGKdbiD4ZM50kC05KrYmmEc12bXFhVYqFv8KNi_Ai495HXrHgfGdJcLw"
ICD_BEARER_TOKEN = get_icd_token()
BASE_URL = "https://id.who.int"

HEADERS = {
    "Accept": "application/json",
    "Authorization": f"Bearer {ICD_BEARER_TOKEN}",
    "API-Version": "v2"
}

def _safe_get_title(item):
    if not item:
        return ""
    t = item.get("title")
    if isinstance(t, dict):
        return t.get("@value") or t.get("value") or ""
    if isinstance(t, str):
        return t
    return item.get("label") or item.get("caption") or ""

def _extract_candidates(resp_json):
    for key in ("destinationEntities", "destination", "entities", "rows", "results", "items"):
        if isinstance(resp_json, dict) and key in resp_json:
            return resp_json.get(key, [])
    if isinstance(resp_json, list):
        return resp_json
    return []

def search_icd(term, linearization="mms", limit=5, sleep_between=0.2):
    """
    Search ICD-11 API for a term.
    linearization: 'mms' or 'tm2'
    Returns a list of dictionaries: [{'id': ..., 'title': ...}, ...]
    """
    q = urllib.parse.quote(term)
    url = f"{BASE_URL}/icd/entity/search?q={q}&linearization={linearization}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        resp = r.json()
        candidates = _extract_candidates(resp)
        results = []
        for c in candidates[:limit]:
            cid = c.get("id") or c.get("@id") or c.get("code") or c.get("uri") or c.get("entity") or c.get("conceptId")
            title = _safe_get_title(c) or c.get("title")
            results.append({"id": cid, "title": title})
        time.sleep(sleep_between)
        return results
    except requests.RequestException as e:
        print(f"ICD API request failed for term '{term}' ({linearization}): {e}")
        return []
    except ValueError:
        print(f"ICD API returned non-JSON for term '{term}' ({linearization}).")
        return []

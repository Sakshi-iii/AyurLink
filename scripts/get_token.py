# scripts/get_token.py
import requests

WHO_TOKEN_URL = "https://icdaccessmanagement.who.int/connect/token"

CLIENT_ID = "a7745502-12d6-44d0-989a-26aead3d9e9b_a2925c06-ef91-49d8-9abc-bb4afb8d0a55"
CLIENT_SECRET = "i99yj0P/SRLimmDc1lYKvgyNMcoa8hxp5WgArG38Zeg="

def get_icd_token():
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "icdapi_access",
        "grant_type": "client_credentials",
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    response = requests.post(WHO_TOKEN_URL, data=data, headers=headers)

    if response.status_code == 200:
        token = response.json()["access_token"]
        return token
    else:
        raise Exception(f"Failed to fetch token: {response.status_code} {response.text}")

if __name__ == "__main__":
    print(get_icd_token())

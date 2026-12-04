import requests
from datetime import datetime, timezone
import keyring

KEYRING_KEY = 'skibidi-toilet'
service_id = 'remember-me-6a13c'


def create_user(username,password):
    #url ends with /user because that is the collection this method adds to
    url = "https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents/users"
    #header needed to add
    headers = {"Content-Type": "application/json"}
    params = {"documentId": username}
    #payload for adding is structured like this
    payload = {
        "fields": {
            "password": {"stringValue": password},
            "date_created": {"timestampValue": datetime.now(timezone.utc).isoformat()}
        }
    }
    response = requests.post(url, json=payload, headers=headers, params=params)
    return 0

def login(username,password):
    url = f"https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents/users/{username}"

    response = requests.get(url)
    if response.status_code != 200:
        print("Login failed")
        return 0
    data = response.json()
    if data["fields"]["password"]["stringValue"] == password:
        keyring.set_password(service_id, KEYRING_KEY, username)
        print("Login successful. User: " + username)
        return 0
    else:
        print("Login failed")
        return 0

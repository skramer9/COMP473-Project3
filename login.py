import requests
from datetime import datetime, timezone



def add_user(username,password):
    #url ends with /user because that is the collection this method adds to
    url = "https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents/user"
    #header needed to add
    headers = {"Content-Type": "application/json"}
    #payload for adding is structured like this
    payload = {
        "fields": {
            "username" : {
                "stringValue": username
            },
            "password": {
                "stringValue": password
            },
            "date_created": {
                "timestampValue": datetime.now(timezone.utc).isoformat(),
            }
        }
    }
    response = requests.post(url, json=payload, headers=headers)

def login(username,password):
    url = "https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents:runQuery"
    payload = {
        "structuredQuery": {
            "from": [{"collectionId": "user"}],
            "where": {
                "compositeFilter": {
                    "op": "AND",
                    "filters": [
                        {
                            "fieldFilter": {
                            "field": {"fieldPath": "username"},
                            "op": "EQUAL",
                            "value": {"stringValue": username}
                            },
                            "fieldFilter": {
                            "field": {"fieldPath": "password"},
                            "op": "EQUAL",
                            "value": {"stringValue": password}
                            }
                        }
                    ]
                }
            }
        }
    }

    response = requests.post(url, json=payload)
    #perhaps temporary, but when I tried it, this was the way If figured to see if the db actually found the username password pair
    if len(response.json()[0]) == 2:
        return username
    else:
        return 0


#add_user(username="remember-me", password="abcd")
username = login("remember-me","lol")
print(username)
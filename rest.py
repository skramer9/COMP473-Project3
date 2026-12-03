import requests
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from typing import Any
import requests
from login import create_user, login
import getpass
import keyring
import time
from login import KEYRING_KEY, service_id



#this is the url for our project, followed by :runQuery, which is needed to query
url = "https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents:runQuery"
userid = keyring.get_password(service_id,KEYRING_KEY)
userurl = f"https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents/users/{userid}:runQuery"
addfile_url = f"https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents/users/{userid}/memories/"
headers = {"Content-Type": "application/json"}
#this is how the query has to be structured
payload = {
    "structuredQuery" : {
        #which collection to query
        "from" : [{"collectionId": "memories"}],
        #filtering
        "where" : {
            "fieldFilter": {
                "field" : {"fieldPath": "user"},
                "op" : "EQUAL",
                "value" : {"stringValue": "test"}
            }
        }
    }
}




def field_filter(field, op, value) -> dict:
    ff = {
        "fieldFilter" : {
            "field" : {"fieldPath": f"`{field}`"},
            "op" : op,
            "value" : value,
        }
    }
    return ff

def run_query(keywords:list[str]=None, timeframe:list[str]=None, savedate:str=None, reqall:bool=False) -> list[dict]:
    filters = []
    if timeframe is not None:
        filters.append(field_filter("date-start", "GREATER_THAN_OR_EQUAL",{"timestampValue": timeframe[0]}))
        filters.append(field_filter("date-end", "LESS_THAN_OR_EQUAL",{"timestampValue": timeframe[1]}))
    if savedate is not None:
        filters.append(field_filter("date-saved", "GREATER_THAN_OR_EQUAL",{"timestampValue": savedate}))
    if keywords is not None:
        filters.append(field_filter(
            "data", "ARRAY_CONTAINS_ANY",
            {"arrayValue": {"values": [{"stringValue": k} for k in keywords]}},
        ))
    query = {"from": [{"collectionId": "memories"}]}

    if len(filters) == 1:
        query["where"] = filters[0]
    elif len(filters) > 1:
        query["where"] = {"compositeFilter": {"op": "AND", "filters": filters}}

    resp = requests.post(userurl, json={"structuredQuery": query})
    body = resp.json()

    if resp.status_code != 200 or (isinstance(body, dict) and "error" in body):
        print(f"Query failed ({resp.status_code}): No matching items with the provided information")
        return []

    docs = [r["document"] for r in body if "document" in r]

    if reqall and keywords:
        docs = [
            d for d in docs
            if set(keywords) <= {v["stringValue"] for v in d["fields"]["data"]["arrayValue"].get("values", [])}
        ]
    unpack_output(docs)
    return docs

def unpack_output(docs:list) -> int:
    for row in docs:
        name = row["name"].split("/")[-1]
        print("id: ", name)
        keyword = row["fields"]["data"]["arrayValue"]["values"]
        wordlist = []
        for item in keyword:
            wordlist.append(item["stringValue"].lstrip(" "))
        print("keywords: ", wordlist)
        if "date-start" in row["fields"]:
            print("start date: ", row["fields"]["date-start"]["timestampValue"])
        if "date-end" in row["fields"]:
            print("end date: ", row["fields"]["date-end"]["timestampValue"])
        if "date-saved" in row["fields"]:
            print("date saved: ", row["fields"]["date-saved"]["timestampValue"])
    return 0

def delete_item(itemid:Any) -> int:

    return 0

def edit_item(itemid:Any, keywords:list[str], timeframe:list[str], savedate:str) -> int:

    return 0

def add_item(keywords:list[str], timeframe:list[str] | None, savedate:str | None) -> int:
    savedate = savedate or datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
    if timeframe is not None:
        datapoint = {
            "fields": {
                "data": {"arrayValue": {"values": [{"stringValue": k} for k in keywords]}},
                "date-start": {"timestampValue": timeframe[0]},
                "date-end": {"timestampValue": timeframe[1]},
                "date-saved": {"timestampValue": savedate},
            }
        }
    else:
        datapoint = {
            "fields": {
                "data": {"arrayValue": {"values": [{"stringValue": k} for k in keywords]}},
                "date-saved": {"timestampValue": savedate},
            }
        }


    x = requests.post(addfile_url, headers=headers, json=datapoint)
    return 0


def add_user():
    username = input("Choose a Username at least 4 characters long: ")
    if len(username) < 4:
        print("Username must be at least 4 characters long.")
        return 0
    #check if username already exists
    url = "https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents/users/"
    x = requests.get(url+username)
    if x.status_code == 404:
        password = getpass.getpass("Enter a Password at least 4 characters long: ", echo_char="*")
        if len(password) < 4:
            print("Password must be at least 4 characters long.")
            return 0
        confirm = getpass.getpass("Confirm Password: ", echo_char="*")
        if password != confirm:
            print("Passwords do not match.")
            return 0
        #calls from login.py
        create_user(username, password)

    else:
        print("Username already exists.")
        return 0
    return 0

def set_user():
    username = input("Username: ")
    password = getpass.getpass("Password: ", echo_char="*")
    login(username, password)

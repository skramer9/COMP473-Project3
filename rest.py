import requests
from datetime import datetime
from typing import Any
import requests

#this is the url for our project, followed by :runQuery, which is needed to query
url="https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents:runQuery"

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

#this sends the query
x = requests.post(url, json=payload)

print(x.text)

def run_query(keywords:list[str], timeframe:list[datetime], savedate:datetime, reqall:bool) -> int:

    return 0

def delete_item(itemid:Any) -> int:

    return 0

def edit_item(itemid:Any, keywords:list[str], timeframe:list[datetime], savedate:datetime) -> int:

    return 0

def add_item(keywords:list[str], timeframe:list[datetime], savedate:datetime) -> int:

    return 0
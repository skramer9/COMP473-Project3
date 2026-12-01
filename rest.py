import requests
from datetime import datetime, timezone
from typing import Any
import requests


#this is the url for our project, followed by :runQuery, which is needed to query
url="https://firestore.googleapis.com/v1/projects/remember-me-6a13c/databases/(default)/documents:runQuery"
username="testuser1"
userurl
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

def field_filter(field, op, value) -> dict:
    ff = {
        "fieldFilter" : {
            "field" : {"fieldPath": f"`{field}`"},
            "op" : op,
            "value" : value
        }
    }
    return ff

def run_query(keywords:list[str]=None, timeframe:list[datetime]=None, savedate:datetime=None, reqall:bool=False) -> int:
    memory = {
        "keywords" : "",
        "fromdate" : "",
        "todate" : "",
        "savedate" : "",
    }
    memories = []
    filters = []
    if timeframe:
        filters.append(fieldfilter("date-start", "GREATER_THAN_OR_EQUAL", { "timestampValue" : timeframe[0].astimezone(timezone.utc).isoformat().replace("+00:00","Z")}))
        filters.append(fieldfilter("date-end", "LESS_THAN_OR_EQUAL", { "timestampValue" : timeframe[1].astimezone(timezone.utc).isoformat().replace("+00:00","Z")}))
    if timeframe is None and savedate:
        filters.append(fieldfilter("date-start", "GREATER_THAN_OR_EQUAL", { "timestampValue" : savedate.astimezone(timezone.utc).isoformat().replace("+00:00","Z")}))
    if keywords is not None and len(keywords) > 0:
        filters.append(fieldfilter("data", "ARRAY_CONTAINS_ANY", keywords))
    if keywords is not None and len(keywords) > 0:
        payload = {
            "structuredQuery" : {
                "from" : [{"collectionId": "memories", "allDescendants": True}],
                "where" : {
                    "fieldFilter" : {
                        "field" : {"fieldPath" : "data"},
                        "op" : "ARRAY_CONTAINS_ANY",
                        "value" : {
                            "arrayValue" : {
                                "values": [{"stringValue": k} for k in keywords]
                            }
                        },
                    }
                },
            }
        }
        x= requests.post(url, json=payload)
        print(x.text)

    return 0

def delete_item(itemid:Any) -> int:

    return 0

def edit_item(itemid:Any, keywords:list[str], timeframe:list[datetime], savedate:datetime) -> int:

    return 0

def add_item(keywords:list[str], timeframe:list[datetime], savedate:datetime) -> int:

    return 0

run_query("test'")
import requests
import json

def getSpecificEmail(mailId):
    r = requests.get(f"https://graph.microsoft.com/v1.0/users/{USER_ID_OR_UPN}/messages/{mailId}", headers=H)
    print(r.status_code, r.reason);
    print(json.dumps(r.json(), indent=4))
    print(r.json().keys())
    return r.json()
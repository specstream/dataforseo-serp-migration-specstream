"""Check the live route without a key. Spends nothing: a call with no key, or a made up key, is refused before any search.

    python check_live.py
"""
import base64
import json
import urllib.error
import urllib.request

HOST = "https://api.specstream.ai/dataforseo"


def call(url, key=None, body=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json", "User-Agent": "dataforseo-migration-check/1.0"}
    if key is not None:
        headers["Authorization"] = "Basic " + base64.b64encode(f"specstream:{key}".encode()).decode()
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=60) as reply:
            return reply.status, json.load(reply)
    except urllib.error.HTTPError as error:
        with error:
            return error.code, json.load(error)


status, about = call(HOST)
assert status == 200 and about["replaces"] == "https://api.dataforseo.com", (status, about)
print(f"{about['base_address']} replaces {about['replaces']}, key as the {about['key']}")
task = [{"keyword": "best crm for dental clinics", "location_code": 2840, "language_code": "en"}]
for label, key in (("no key", None), ("made up key", "made-up-key")):
    status, reply = call(HOST + "/v3/serp/google/organic/live/regular", key, task)
    assert status == 401 and reply.get("status_code") == 40100 and reply.get("tasks") is None, (status, reply)
    print(f"{label:12} 401 status_code 40100: {reply['status_message']}")
print("The route answers in DataForSEO's own shape. Set SPECSTREAM_API_KEY to search.")

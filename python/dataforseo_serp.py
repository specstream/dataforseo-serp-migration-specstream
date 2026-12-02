"""DataForSEO's live Google SERP, answered by SpecStream. Standard library only, Python 3.9+.

The one line that moves: HOST. DataForSEO's path, task array, Basic auth and reply stay as they are; the key is the
Basic auth password, with any login.

    export SPECSTREAM_API_KEY=your_key
    python python/dataforseo_serp.py "best crm for dental clinics"
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request

HOST = os.environ.get("DATAFORSEO_HOST", "https://api.specstream.ai/dataforseo")  # was https://api.dataforseo.com
OK = 20000


class DataForSEOError(RuntimeError):
    def __init__(self, http: int, code: int, message: str):
        super().__init__(f"{code} {message} (HTTP {http})")
        self.http, self.code, self.message = http, code, message


def live(keyword: str, location_code: int = 2840, language_code: str = "en", depth: int = 10, form: str = "regular",
         key: str | None = None, **more) -> dict:
    """POST /v3/serp/google/organic/live/<regular|advanced> with one task. Returns the task's first result.

    DataForSEO answers many errors with HTTP 200 and the code in status_code, on the call or on the task,
    so both are checked here."""
    key = key if key is not None else os.environ.get("SPECSTREAM_API_KEY", "")
    auth = base64.b64encode(f"specstream:{key}".encode()).decode()
    task = {"keyword": keyword, "location_code": location_code, "language_code": language_code, "depth": depth, **more}
    request = urllib.request.Request(
        f"{HOST}/v3/serp/google/organic/live/{form}", data=json.dumps([task]).encode(), method="POST",
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json", "User-Agent": "dataforseo-migration-example/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            http, reply = response.status, json.load(response)
    except urllib.error.HTTPError as error:
        try:
            http, reply = error.code, json.load(error)
        except ValueError:
            http, reply = error.code, {"status_code": error.code * 100, "status_message": str(error.reason)}
        finally:
            error.close()
    if reply.get("status_code") != OK:
        raise DataForSEOError(http, int(reply.get("status_code") or 0), str(reply.get("status_message") or ""))
    first = (reply.get("tasks") or [None])[0] or {}
    if first.get("status_code") != OK:
        raise DataForSEOError(http, int(first.get("status_code") or 0), str(first.get("status_message") or "no task"))
    return (first.get("result") or [{}])[0] or {}


def organic(result: dict) -> list[dict]:
    """The organic items as (rank, title, url, domain, description), with a missing field read as empty."""
    return [
        {"rank": i.get("rank_absolute"), "title": i.get("title") or "", "url": i.get("url") or "",
         "domain": i.get("domain") or "", "description": i.get("description") or ""}
        for i in result.get("items") or []
        if i.get("type") == "organic"
    ]


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    try:
        result = live(" ".join(argv))
    except DataForSEOError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{result.get('se_results_count') or 0:,} results for {result.get('keyword', '')!r}")
    for item in organic(result):
        print(f"{item['rank']:>2}. {item['title']}\n    {item['url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

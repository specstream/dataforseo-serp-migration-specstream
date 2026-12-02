"""The official dataforseo-client, answered by SpecStream: the one line that moves is host.

    pip install -r requirements.txt
    export SPECSTREAM_API_KEY=your_key
    python python/dataforseo_client_example.py "best crm for dental clinics"
"""
import os
import sys

from dataforseo_client import api_client as dfs_api_provider
from dataforseo_client import configuration as dfs_config
from dataforseo_client.api.serp_api import SerpApi
from dataforseo_client.models.serp_google_organic_live_regular_request_info import SerpGoogleOrganicLiveRegularRequestInfo

config = dfs_config.Configuration(
    host=os.environ.get("DATAFORSEO_HOST", "https://api.specstream.ai/dataforseo"),  # was https://api.dataforseo.com
    username="specstream",                        # any login: only the password is read
    password=os.environ.get("SPECSTREAM_API_KEY", ""),
)


def main(keyword: str) -> None:
    with dfs_api_provider.ApiClient(config) as client:
        reply = SerpApi(client).google_organic_live_regular(
            [SerpGoogleOrganicLiveRegularRequestInfo(keyword=keyword, location_code=2840, language_code="en", depth=10)]
        )
    task = (reply.tasks or [None])[0]
    if reply.status_code != 20000 or task is None or task.status_code != 20000:
        raise SystemExit(f"{reply.status_code} {reply.status_message}; task: {task and task.status_message}")
    for item in task.result[0].items or []:
        print(f"{item.rank_absolute:>2}. {item.title}\n    {item.url}")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "best crm for dental clinics")

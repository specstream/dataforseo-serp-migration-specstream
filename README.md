# Move from the DataForSEO SERP API to SpecStream in one line

Keep your DataForSEO code and its official client. Set the host to `https://api.specstream.ai/dataforseo` in place of `https://api.dataforseo.com` and put a [SpecStream](https://specstream.ai/migrate/dataforseo?src=gh-dataforseo-migration) key where your DataForSEO password was. The path, the task array, Basic auth and the reply stay DataForSEO's own; the login is not read.

```diff
  config = configuration.Configuration(
-     host="https://api.dataforseo.com",
+     host="https://api.specstream.ai/dataforseo",
      username="any",
      password=os.environ["SPECSTREAM_API_KEY"],
  )
```

SpecStream is the live web data engine: first on WideSearch and 99 on SimpleQA Verified ([benchmarks](https://specstream.ai/benchmarks)). Each live task is one search on its fast tier, at a 937 ms median over 6,548 live calls in the 7 days to December 1, 2026, for $1 per 1,000 tasks of up to 10 results. Tested with `dataforseo-client` 2.1.14.

## Python, with the official client

```python
import os
from dataforseo_client import api_client, configuration
from dataforseo_client.api.serp_api import SerpApi
from dataforseo_client.models.serp_google_organic_live_regular_request_info import SerpGoogleOrganicLiveRegularRequestInfo

config = configuration.Configuration(
    host="https://api.specstream.ai/dataforseo",          # was https://api.dataforseo.com
    username="any", password=os.environ["SPECSTREAM_API_KEY"],
)
with api_client.ApiClient(config) as client:
    reply = SerpApi(client).google_organic_live_regular(
        [SerpGoogleOrganicLiveRegularRequestInfo(keyword="best crm for dental clinics", location_code=2840, language_code="en")]
    )
for item in reply.tasks[0].result[0].items:
    print(item.rank_absolute, item.title, item.url)
```

Run it: `pip install -r requirements.txt && python python/dataforseo_client_example.py "your keyword"`. [`python/dataforseo_serp.py`](python/dataforseo_serp.py) makes the same call with the standard library only, and checks `status_code` on the call and on the task, since DataForSEO answers many errors with HTTP 200.

## Node

[`node/dataforseoSerp.mjs`](node/dataforseoSerp.mjs), with `fetch` only, for Node 18 and later:

```js
import { live, organic } from './node/dataforseoSerp.mjs'

for (const item of organic(await live('best crm for dental clinics', { locationCode: 2840 }))) console.log(item.rank, item.title, item.url)
```

## cURL

```bash
curl https://api.specstream.ai/dataforseo/v3/serp/google/organic/live/regular \
  -u "any:$SPECSTREAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '[{"keyword": "best crm for dental clinics", "location_code": 2840, "language_code": "en"}]'
```

## What carries over

| DataForSEO | On SpecStream |
|---|---|
| `POST /v3/serp/google/organic/live/regular` and `.../live/advanced` | `/dataforseo/v3/serp/google/organic/live/regular` and `.../advanced` |
| `POST /v3/serp/google/images/live/advanced` | `/dataforseo/v3/serp/google/images/live/advanced` |
| One task a live call: `keyword` (up to 700 characters), `location_code` or `location_name`, `language_code` or `language_name`, `depth` (10 by default, up to 200), `device`, `os`, `se_domain`, `tag` | the same; a country's `location_code` (2840 the United States, 2276 Germany) sets the search's country |
| `tasks[].result[].items[]` with `type`, `rank_group`, `rank_absolute`, `domain`, `title`, `description`, `url`, `breadcrumb`; `se_results_count`, `items_count`, `check_url` | the same, with the advanced fields on `/advanced` |
| `status_code` 20000 on success; errors with HTTP 200 and their code on the call (40502, 40000) or on the task (40501); 40100 with HTTP 401 | the same |

Each reply also carries a `specstream` object with the `request_id` and the `price_usd` of the call.

## Prices

| | Price |
|---|---|
| A live task with up to 10 results (`depth` 10, the default) | $0.001, which is $1 per 1,000 |
| Each started block of 10 more results | $0.0012 more: `depth` 100 is $0.0118 |
| Free credit on sign up | $2, which is 2,000 fast searches, no card |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

The default search tier is $5 per 1,000 on [`/v1/web-search`](https://specstream.ai/search-api), and the Extract API reads any page as Markdown for $0.80 per 1,000 pages.

## Check it without a key

```bash
python check_live.py
```

```
https://api.specstream.ai/dataforseo replaces https://api.dataforseo.com, key as the password of Basic auth (any login)
no key       401 status_code 40100: You are not authorized to access this resource.
made up key  401 status_code 40100: You are not authorized to access this resource.
The route answers in DataForSEO's own shape. Set SPECSTREAM_API_KEY to search.
```

A call with no key or a made up key is refused before any search runs, so the check spends nothing. With a made up key, the official client raises `ApiException` with status 401, as it does on DataForSEO.

## Test

```bash
pip install -r requirements.txt        # optional: adds the official client test
python -m unittest discover -s tests -v
node --test node/test.mjs
```

The tests run against a local stand-in for the route that answers the replies in `tests/fixtures` (an error inside HTTP 200 with `tasks` null, a failed task, an empty title, no items), so they need no key and spend nothing.

## Links

* DataForSEO migration guide: [specstream.ai/migrate/dataforseo](https://specstream.ai/migrate/dataforseo)
* All 70 drop-in APIs on 78 routes: [specstream.ai/docs/integrations/drop-in-search](https://specstream.ai/docs/integrations/drop-in-search)
* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)
* Get a key: [specstream.ai/workspace](https://specstream.ai/workspace)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT

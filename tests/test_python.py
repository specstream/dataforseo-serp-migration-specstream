import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "tests"))

import dataforseo_serp  # noqa: E402
import fake_dataforseo  # noqa: E402

try:
    from dataforseo_client import api_client, configuration
    from dataforseo_client.api.serp_api import SerpApi
    from dataforseo_client.models.serp_google_organic_live_regular_request_info import SerpGoogleOrganicLiveRegularRequestInfo
except ImportError:  # dataforseo-client is optional for the standard library client
    SerpApi = None


class DataForSEOMigrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.host = fake_dataforseo.start()
        dataforseo_serp.HOST = cls.host

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        fake_dataforseo.Handler.seen.clear()

    def test_same_path_task_array_and_basic_auth_password(self):
        dataforseo_serp.live("best crm for dental clinics", depth=20, form="advanced", key="test-key", device="mobile")
        call = fake_dataforseo.Handler.seen[-1]
        self.assertEqual(call["path"], "/v3/serp/google/organic/live/advanced")
        self.assertEqual(call["tasks"], [{"keyword": "best crm for dental clinics", "location_code": 2840,
                                          "language_code": "en", "depth": 20, "device": "mobile"}])
        self.assertEqual(call["password"], "test-key")

    def test_organic_items_with_empty_fields(self):
        items = dataforseo_serp.organic(dataforseo_serp.live("best crm", key="k"))
        self.assertEqual([i["rank"] for i in items], [1, 2])
        self.assertEqual(items[1]["title"], "")
        self.assertEqual(dataforseo_serp.organic({"items": None}), [])

    def test_no_items(self):
        self.assertEqual(dataforseo_serp.organic(dataforseo_serp.live("nothing at all", key="k")), [])

    def test_task_error_inside_http_200(self):
        with self.assertRaises(dataforseo_serp.DataForSEOError) as caught:
            dataforseo_serp.live("", key="k")
        self.assertEqual((caught.exception.http, caught.exception.code), (200, 40501))

    def test_unauthorized_with_tasks_null(self):
        with self.assertRaises(dataforseo_serp.DataForSEOError) as caught:
            dataforseo_serp.live("q", key="")
        self.assertEqual((caught.exception.http, caught.exception.code), (401, 40100))

    def test_command_line(self):
        os.environ["SPECSTREAM_API_KEY"] = "k"
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(dataforseo_serp.main(["best", "crm"]), 0)
        self.assertIn("Best dental CRM software 2026", out.getvalue())

    @unittest.skipIf(SerpApi is None, "pip install dataforseo-client to test the official client")
    def test_official_client_with_host(self):
        config = configuration.Configuration(host=self.host, username="any", password="test-key")
        with api_client.ApiClient(config) as client:
            reply = SerpApi(client).google_organic_live_regular(
                [SerpGoogleOrganicLiveRegularRequestInfo(keyword="best crm", location_code=2840, language_code="en")])
        self.assertEqual(reply.status_code, 20000)
        self.assertEqual(reply.tasks[0].result[0].items[0].title, "Best dental CRM software 2026")
        self.assertEqual(fake_dataforseo.Handler.seen[-1]["password"], "test-key")


if __name__ == "__main__":
    unittest.main()

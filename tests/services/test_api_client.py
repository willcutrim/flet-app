import unittest
from http.client import RemoteDisconnected
from unittest.mock import patch
from urllib.error import URLError

from services.api_client import ApiClient, ApiClientError


class ApiClientNetworkErrorTest(unittest.TestCase):
    def test_timeout_error_has_retry_message(self):
        client = ApiClient(base_url="http://api.test", timeout=1)

        with patch("services.api_client.urlopen", side_effect=TimeoutError()):
            with self.assertRaises(ApiClientError) as context:
                client.get("/slow", authenticated=False)

        self.assertEqual(context.exception.code, "timeout")
        self.assertIn("demorou para responder", context.exception.message)

    def test_url_error_timeout_reason_is_timeout(self):
        client = ApiClient(base_url="http://api.test", timeout=2)

        with patch(
            "services.api_client.urlopen",
            side_effect=URLError(TimeoutError("timed out")),
        ):
            with self.assertRaises(ApiClientError) as context:
                client.get("/slow", authenticated=False)

        self.assertEqual(context.exception.code, "timeout")
        self.assertEqual(context.exception.details["timeout_seconds"], 2)

    def test_interrupted_connection_has_connection_message(self):
        client = ApiClient(base_url="http://api.test", timeout=1)

        with patch(
            "services.api_client.urlopen",
            side_effect=RemoteDisconnected("closed"),
        ):
            with self.assertRaises(ApiClientError) as context:
                client.get("/unstable", authenticated=False)

        self.assertEqual(context.exception.code, "connection_error")
        self.assertIn("interrompida", context.exception.message)


if __name__ == "__main__":
    unittest.main()

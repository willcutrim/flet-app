import unittest
from unittest.mock import patch

from services.api_client import ApiClientError
from services.auth_service import AuthService
from state.auth_state import auth_state


class AuthServiceRecoverableErrorTest(unittest.TestCase):
    def setUp(self):
        auth_state.logout()

    def tearDown(self):
        auth_state.logout()

    def test_refresh_timeout_keeps_current_session(self):
        service = AuthService()
        auth_state.login(
            {"id": 1, "email": "admin@example.com"},
            access_token="access-token",
            refresh_token="refresh-token",
        )

        with patch.object(
            service.api_client,
            "post",
            side_effect=ApiClientError("A API demorou.", code="timeout"),
        ):
            with self.assertRaises(ApiClientError):
                service.refresh_access_token()

        self.assertTrue(auth_state.is_authenticated())

    def test_refresh_auth_error_clears_current_session(self):
        service = AuthService()
        auth_state.login(
            {"id": 1, "email": "admin@example.com"},
            access_token="access-token",
            refresh_token="refresh-token",
        )

        with patch.object(
            service.api_client,
            "post",
            side_effect=ApiClientError("Token invalido.", status_code=401),
        ):
            refreshed = service.refresh_access_token()

        self.assertFalse(refreshed)
        self.assertFalse(auth_state.is_authenticated())

    def test_login_keeps_success_when_me_has_recoverable_error(self):
        service = AuthService()

        with patch.object(
            service.api_client,
            "post",
            return_value={
                "tokens": {"access": "access-token", "refresh": "refresh-token"},
                "user": {"id": 1, "email": "admin@example.com", "role": "admin"},
            },
        ), patch.object(
            service,
            "load_me",
            return_value={
                "success": False,
                "error": "A API demorou para responder.",
                "user": None,
                "should_logout": False,
            },
        ):
            result = service.login("admin@example.com", "secret")

        self.assertTrue(result["success"])
        self.assertEqual(result["warning"], "A API demorou para responder.")
        self.assertTrue(auth_state.is_authenticated())


if __name__ == "__main__":
    unittest.main()

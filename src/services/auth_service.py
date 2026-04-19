from core import session
from core.config import AUTH_LOGIN_ENDPOINT, AUTH_ME_ENDPOINT, AUTH_REFRESH_ENDPOINT
from services.api_client import ApiClientError, api_client, response_object
from state.auth_state import auth_state


class AuthService:
    def __init__(self):
        self.api_client = api_client
        self.auth_state = auth_state
        self.api_client.set_refresh_handler(self.refresh_access_token)

    def login(self, email: str, password: str, page=None) -> dict:
        email = (email or "").strip()
        password = (password or "").strip()

        if email and "@" not in email:
            return {
                "success": False,
                "error": "Informe um email valido.",
                "user": None,
            }

        if not email or not password:
            return {
                "success": False,
                "error": "Informe email e senha.",
                "user": None,
            }

        try:
            response = self.api_client.post(
                AUTH_LOGIN_ENDPOINT,
                data={"email": email, "password": password},
                retry_on_unauthorized=False,
                authenticated=False,
            )
            data = _response_dict(response)
            tokens = data.get("tokens") or {}
            access_token = tokens.get("access")
            refresh_token = tokens.get("refresh")

            if not access_token or not refresh_token:
                return {
                    "success": False,
                    "error": "Login retornou tokens invalidos.",
                    "user": None,
                }

            user_data = _normalize_session_user(data)
            self.auth_state.login(
                user_data,
                access_token=access_token,
                refresh_token=refresh_token,
                page=page,
            )

            me_result = self.load_me(page=page)
            if not me_result["success"]:
                if me_result.get("should_logout"):
                    self.auth_state.logout(page=page)
                    return me_result

                return {
                    "success": True,
                    "error": None,
                    "warning": me_result["error"],
                    "user": self.auth_state.user,
                }

            return {
                "success": True,
                "error": None,
                "warning": None,
                "user": self.auth_state.user,
            }
        except ApiClientError as exc:
            if _login_should_logout(exc):
                self.auth_state.logout(page=page)
            return {
                "success": False,
                "error": _friendly_error(exc, invalid_credentials=True),
                "warning": None,
                "user": None,
            }

    def load_me(self, page=None) -> dict:
        try:
            response = self.api_client.get(AUTH_ME_ENDPOINT)
            data = _response_dict(response)
            user_data = _normalize_session_user(data)
            self.auth_state.login(
                user_data,
                access_token=session.get_access_token(),
                refresh_token=session.get_refresh_token(),
                page=page,
            )

            return {
                "success": True,
                "error": None,
                "warning": None,
                "user": user_data,
                "should_logout": False,
            }
        except ApiClientError as exc:
            should_logout = _session_should_logout(exc)
            if should_logout:
                self.auth_state.logout(page=page)
            return {
                "success": False,
                "error": _friendly_error(exc),
                "warning": None,
                "user": None,
                "should_logout": should_logout,
            }

    def refresh_access_token(self) -> bool:
        refresh_token = session.get_refresh_token()
        if not refresh_token:
            return False

        try:
            response = self.api_client.post(
                AUTH_REFRESH_ENDPOINT,
                data={"refresh": refresh_token},
                retry_on_unauthorized=False,
                authenticated=False,
            )
            data = _response_dict(response)
            tokens = data.get("tokens") or data
            access_token = tokens.get("access")
            if not access_token:
                return False

            self.auth_state.login(
                self.auth_state.user,
                access_token=access_token,
                refresh_token=tokens.get("refresh") or refresh_token,
            )
            return True
        except ApiClientError as exc:
            if _refresh_should_logout(exc):
                self.auth_state.logout()
                return False
            raise

    def restore_session(self, page=None) -> bool:
        self.auth_state.restore(page=page)
        if not self.auth_state.is_authenticated():
            return False

        result = self.load_me(page=page)
        return result["success"]

    def logout(self, page=None):
        self.auth_state.logout(page=page)


def _response_dict(response) -> dict:
    return response_object(response)


def _normalize_session_user(data: dict) -> dict:
    user = data.get("user") or data
    current_company = data.get("current_company") or user.get("current_company") or {}
    profile = data.get("profile") or user.get("profile") or user.get("role") or ""

    return {
        "id": user.get("id"),
        "nome": user.get("name") or user.get("nome") or user.get("email") or "",
        "name": user.get("name") or user.get("nome") or "",
        "email": user.get("email") or "",
        "role": profile,
        "perfil": profile,
        "current_company": current_company,
        "companies": data.get("companies") or [],
        "permissions": data.get("permissions") or [],
    }


def _friendly_error(exc: ApiClientError, invalid_credentials: bool = False) -> str:
    if invalid_credentials and exc.status_code == 401:
        return "Email ou senha invalidos."

    if exc.status_code == 401:
        return "Sessao expirada. Entre novamente."

    if exc.status_code == 400:
        return exc.message

    return exc.message


def _login_should_logout(exc: ApiClientError) -> bool:
    return exc.status_code == 401


def _session_should_logout(exc: ApiClientError) -> bool:
    return exc.status_code == 401


def _refresh_should_logout(exc: ApiClientError) -> bool:
    return exc.status_code in (400, 401)


auth_service = AuthService()

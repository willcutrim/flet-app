import json
import socket
from http.client import RemoteDisconnected
from json import JSONDecodeError
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from core import session
from core.config import API_BASE_URL, API_TIMEOUT_SECONDS


class ApiClientError(Exception):
    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        details=None,
        code: str | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details if details is not None else {}
        self.code = code


class ApiClient:
    def __init__(self, base_url: str = API_BASE_URL, timeout: float = API_TIMEOUT_SECONDS):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.refresh_handler = None

    def set_refresh_handler(self, refresh_handler):
        self.refresh_handler = refresh_handler

    def get(
        self,
        endpoint: str,
        params: dict | None = None,
        headers: dict | None = None,
        authenticated: bool = True,
    ):
        return self._request(
            "GET",
            endpoint,
            params=params,
            headers=headers,
            authenticated=authenticated,
        )

    def post(
        self,
        endpoint: str,
        data: dict | None = None,
        headers: dict | None = None,
        retry_on_unauthorized: bool = True,
        authenticated: bool = True,
    ):
        return self._request(
            "POST",
            endpoint,
            data=data,
            headers=headers,
            retry_on_unauthorized=retry_on_unauthorized,
            authenticated=authenticated,
        )

    def put(
        self,
        endpoint: str,
        data: dict | None = None,
        headers: dict | None = None,
        authenticated: bool = True,
    ):
        return self._request(
            "PUT",
            endpoint,
            data=data,
            headers=headers,
            authenticated=authenticated,
        )

    def patch(
        self,
        endpoint: str,
        data: dict | None = None,
        headers: dict | None = None,
        authenticated: bool = True,
    ):
        return self._request(
            "PATCH",
            endpoint,
            data=data,
            headers=headers,
            authenticated=authenticated,
        )

    def delete(
        self,
        endpoint: str,
        data: dict | None = None,
        headers: dict | None = None,
        authenticated: bool = True,
    ):
        return self._request(
            "DELETE",
            endpoint,
            data=data,
            headers=headers,
            authenticated=authenticated,
        )

    def _request(
        self,
        method: str,
        endpoint: str,
        data: dict | None = None,
        params: dict | None = None,
        headers: dict | None = None,
        retry_on_unauthorized: bool = True,
        authenticated: bool = True,
    ):
        body = None
        if data is not None:
            body = json.dumps(data).encode("utf-8")

        request = Request(
            self._build_url(endpoint, params=params),
            data=body,
            headers=self._build_headers(headers, authenticated=authenticated),
            method=method,
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                return self._decode_response(response.read())
        except HTTPError as exc:
            payload = self._decode_error(exc)
            if (
                exc.code == 401
                and retry_on_unauthorized
                and self.refresh_handler is not None
                and self.refresh_handler()
            ):
                return self._request(
                    method,
                    endpoint,
                    data=data,
                    params=params,
                    headers=headers,
                    retry_on_unauthorized=False,
                    authenticated=authenticated,
                )

            raise self._build_error(payload, exc.code) from exc
        except TimeoutError as exc:
            raise _timeout_error(self.timeout) from exc
        except URLError as exc:
            if _is_timeout_reason(exc.reason):
                raise _timeout_error(self.timeout) from exc

            raise ApiClientError(
                "Nao foi possivel conectar com a API. Verifique o backend.",
                code="connection_error",
            ) from exc
        except (ConnectionError, RemoteDisconnected, OSError) as exc:
            raise ApiClientError(
                "A conexao com a API foi interrompida. Tente novamente.",
                code="connection_error",
            ) from exc

    def _build_url(self, endpoint: str, params: dict | None = None) -> str:
        path = endpoint if endpoint.startswith("/") else f"/{endpoint}"
        url = f"{self.base_url}{path}" if self.base_url else path

        if params:
            clean_params = {
                key: value
                for key, value in params.items()
                if value is not None and value != ""
            }
            if clean_params:
                url = f"{url}?{urlencode(clean_params)}"

        return url

    def _build_headers(
        self,
        headers: dict | None = None,
        authenticated: bool = True,
    ) -> dict:
        base_headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        access_token = session.get_access_token()
        if authenticated and access_token:
            base_headers["Authorization"] = f"Bearer {access_token}"

        if headers:
            base_headers.update(headers)

        return base_headers

    def _decode_response(self, raw_body: bytes):
        if not raw_body:
            return None

        try:
            return json.loads(raw_body.decode("utf-8"))
        except (JSONDecodeError, UnicodeDecodeError) as exc:
            raise ApiClientError(
                "A API retornou uma resposta invalida.",
                code="invalid_response",
            ) from exc

    def _decode_error(self, exc: HTTPError):
        try:
            return self._decode_response(exc.read()) or {}
        except (ApiClientError, JSONDecodeError, UnicodeDecodeError):
            return {}

    def _build_error(self, payload, status_code: int) -> ApiClientError:
        if isinstance(payload, dict):
            error = payload.get("error") or {}
            if isinstance(error, dict):
                message = error.get("message")
                details = error.get("details")
                code = error.get("code")
            else:
                message = str(error)
                details = {}
                code = None

            message = (
                message
                or payload.get("detail")
                or payload.get("message")
                or _default_error_message(status_code)
            )
            details = details or {
                key: value
                for key, value in payload.items()
                if key not in ("success", "error", "message", "detail")
            }
            if details and (code == "VALIDATION_ERROR" or status_code == 400):
                message = _format_validation_details(details) or message
            return ApiClientError(message, status_code, details, code)

        return ApiClientError(_default_error_message(status_code), status_code)


def _default_error_message(status_code: int) -> str:
    if status_code == 400:
        return "Revise os dados informados."
    if status_code == 401:
        return "Sessao invalida ou expirada."
    if status_code == 403:
        return "Seu perfil nao tem permissao para esta acao."
    if status_code == 404:
        return "Registro nao encontrado."
    return "Nao foi possivel concluir a operacao."


def _timeout_error(timeout: float) -> ApiClientError:
    return ApiClientError(
        "A API demorou para responder. Tente novamente em instantes.",
        details={"timeout_seconds": timeout},
        code="timeout",
    )


def _is_timeout_reason(reason) -> bool:
    return (
        isinstance(reason, (TimeoutError, socket.timeout))
        or "timed out" in str(reason).lower()
    )


def _format_validation_details(details) -> str:
    if not isinstance(details, dict):
        return ""

    messages = []
    for field, value in details.items():
        if isinstance(value, list):
            text = ", ".join(str(item) for item in value)
        elif isinstance(value, dict):
            text = _format_validation_details(value)
        else:
            text = str(value)

        if text:
            messages.append(f"{field}: {text}")

    return " | ".join(messages)


def response_data(response):
    if isinstance(response, dict):
        return response.get("data", response)
    return response


def response_object(response) -> dict:
    data = response_data(response)
    if isinstance(data, dict):
        return data

    raise ApiClientError(
        "A API retornou dados em formato inesperado.",
        code="invalid_response",
    )


def response_list(response) -> list:
    data = response_data(response)

    if isinstance(data, dict):
        results = data.get("results")
        if isinstance(results, list):
            return results

    if isinstance(data, list):
        return data

    return []


api_client = ApiClient()

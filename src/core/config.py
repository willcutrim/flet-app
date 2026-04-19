import os


API_BASE_URL = os.getenv("PDV_API_BASE_URL", "http://127.0.0.1:8000/api/v1")
API_TIMEOUT_SECONDS = float(os.getenv("PDV_API_TIMEOUT_SECONDS", "10"))

AUTH_LOGIN_ENDPOINT = "/auth/login/"
AUTH_REFRESH_ENDPOINT = "/auth/refresh/"
AUTH_ME_ENDPOINT = "/auth/me/"

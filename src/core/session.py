SESSION_STORAGE_KEY = "pdv.session"

_access_token = None
_refresh_token = None
_user = None


def save_session(
    access_token: str | None,
    refresh_token: str | None,
    user: dict | None,
    page=None,
):
    global _access_token, _refresh_token, _user

    _access_token = access_token
    _refresh_token = refresh_token
    _user = user or None

    if page is not None:
        _save_page_session(page)


def restore_session(page=None) -> dict:
    if page is not None:
        _restore_page_session(page)

    return get_session()


def clear_session(page=None):
    global _access_token, _refresh_token, _user

    _access_token = None
    _refresh_token = None
    _user = None

    if page is not None:
        storage = getattr(page, "client_storage", None)
        if storage is not None:
            try:
                storage.remove(SESSION_STORAGE_KEY)
            except Exception:
                pass


def get_session() -> dict:
    return {
        "access_token": _access_token,
        "refresh_token": _refresh_token,
        "user": _user,
    }


def get_access_token() -> str | None:
    return _access_token


def get_refresh_token() -> str | None:
    return _refresh_token


def get_user() -> dict | None:
    return _user


def is_session_available() -> bool:
    return bool(_access_token and _user)


def _save_page_session(page):
    storage = getattr(page, "client_storage", None)
    if storage is None:
        return

    try:
        storage.set(SESSION_STORAGE_KEY, get_session())
    except Exception:
        pass


def _restore_page_session(page):
    global _access_token, _refresh_token, _user

    storage = getattr(page, "client_storage", None)
    if storage is None:
        return

    try:
        data = storage.get(SESSION_STORAGE_KEY)
    except Exception:
        return

    if not isinstance(data, dict):
        return

    _access_token = data.get("access_token")
    _refresh_token = data.get("refresh_token")
    _user = data.get("user")

from core import session


class AuthState:
    def __init__(self):
        self.user = None
        self.access_token = None
        self.refresh_token = None

    def login(
        self,
        user_data: dict,
        access_token: str | None = None,
        refresh_token: str | None = None,
        page=None,
    ):
        self.user = user_data
        self.access_token = access_token
        self.refresh_token = refresh_token
        session.save_session(access_token, refresh_token, user_data, page=page)

    def logout(self, page=None):
        self.user = None
        self.access_token = None
        self.refresh_token = None
        session.clear_session(page=page)

    def restore(self, page=None):
        restored = session.restore_session(page)
        self.user = restored.get("user")
        self.access_token = restored.get("access_token")
        self.refresh_token = restored.get("refresh_token")

    def is_authenticated(self) -> bool:
        return self.user is not None and self.access_token is not None


auth_state = AuthState()

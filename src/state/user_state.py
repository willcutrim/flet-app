from models.mock_users import MOCK_USERS, get_user_by_id
from services.api_client import ApiClientError
from services.user_service import user_service


class UserState:
    def __init__(self):
        self.users = list(MOCK_USERS)
        self.last_error = None
        self.using_fallback = True

    def load_users(self, search: str = ""):
        try:
            self.users = user_service.list_users(search=search)
            self.last_error = None
            self.using_fallback = False
        except ApiClientError as exc:
            self.last_error = exc.message
            self.using_fallback = True

        return self.search_users(search)

    def search_users(self, search: str = ""):
        query = search.strip().lower()
        if not query:
            return list(self.users)

        return [
            user
            for user in self.users
            if query in user.name.lower()
            or query in user.email.lower()
            or query in user.phone.lower()
            or query in user.role.lower()
        ]

    def get_user(self, user_id):
        user = self._find_local(user_id)
        if user is not None and self.using_fallback:
            return user

        try:
            user = user_service.get_user(user_id)
            if user is not None:
                self._upsert(user)
            self.last_error = None
            self.using_fallback = False
            return user
        except ApiClientError as exc:
            self.last_error = exc.message
            fallback = self._find_local(user_id)
            return fallback or get_user_by_id(_safe_int(user_id))

    def save_user(self, user_data: dict, user_id=None):
        try:
            user = user_service.save_user(user_data, user_id=user_id)
            self._upsert(user)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "user": user, "error": None}
        except ApiClientError as exc:
            return {"success": False, "user": None, "error": exc.message}

    def inactivate_user(self, user_id):
        try:
            user = user_service.inactivate_user(user_id)
            self._upsert(user)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "user": user, "error": None}
        except ApiClientError as exc:
            return {"success": False, "user": None, "error": exc.message}

    def _find_local(self, user_id):
        normalized_id = str(user_id)
        for user in self.users:
            if (
                str(user.id) == normalized_id
                or str(getattr(user, "membership_id", "")) == normalized_id
            ):
                return user
        return None

    def _upsert(self, user):
        for index, current in enumerate(self.users):
            if str(current.id) == str(user.id):
                self.users[index] = user
                return

        self.users.insert(0, user)


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


user_state = UserState()

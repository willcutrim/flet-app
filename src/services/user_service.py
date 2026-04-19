from models.dto.user_dto import UserDTO
from services.api_client import api_client, response_list, response_object


USER_ROLES = ["admin", "gerente", "vendedor"]


class UserService:
    endpoint = "/accounts/"

    def list_users(self, search: str = "") -> list[UserDTO]:
        params = {"search": search}
        return [
            _user_from_api(item)
            for item in response_list(api_client.get(self.endpoint, params=params))
        ]

    def get_user(self, user_id) -> UserDTO | None:
        if not user_id:
            return None

        return _user_from_api(response_object(api_client.get(f"{self.endpoint}{user_id}/")))

    def save_user(self, user_data: dict, user_id=None):
        if user_id:
            return _user_from_api(
                response_object(
                    api_client.patch(
                        f"{self.endpoint}{user_id}/",
                        data=_user_to_api(user_data),
                    )
                )
            )

        return _user_from_api(
            response_object(api_client.post(self.endpoint, data=_user_to_api(user_data)))
        )

    def inactivate_user(self, user_id):
        return _user_from_api(
            response_object(api_client.post(f"{self.endpoint}{user_id}/inactivate/"))
        )


def _user_from_api(data: dict) -> UserDTO:
    user = UserDTO(
        id=data.get("user_id") or data.get("id") or data.get("membership_id"),
        name=data.get("name") or "",
        email=data.get("email") or "",
        phone=data.get("phone") or "",
        role=data.get("profile") or data.get("role") or "",
        active=bool(data.get("membership_is_active", data.get("user_is_active", data.get("active", True)))),
    )
    user.user_id = data.get("user_id") or data.get("id")
    user.membership_id = data.get("membership_id") or data.get("id")
    return user


def _user_to_api(user_data: dict) -> dict:
    payload = {
        "name": user_data.get("name", ""),
        "email": user_data.get("email", ""),
        "phone": user_data.get("phone", ""),
        "profile": _role_to_api(user_data.get("role") or user_data.get("profile") or USER_ROLES[-1]),
    }

    if "active" in user_data:
        payload["membership_is_active"] = bool(user_data["active"])

    password = user_data.get("password")
    if password:
        payload["password"] = password

    return payload


def _role_to_api(value: str) -> str:
    return "vendedor" if value == "vendedor/caixa" else value


user_service = UserService()

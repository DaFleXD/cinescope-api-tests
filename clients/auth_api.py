from requests import Response, Session

from config.base_urls import AUTH_BASE_URL
from custom_requester.custom_requester import CustomRequester


class AuthApi(CustomRequester):
    def __init__(self, session: Session):
        super().__init__(session, AUTH_BASE_URL)

    def login_user(self, credentials: dict, expected_status=200, **kwargs) -> Response:
        return self.send_request(
            "POST",
            "/login",
            data=credentials,
            expected_status=expected_status,
            **kwargs,
        )

    def authenticate(self, credentials: dict) -> None:
        token = self.login_user(credentials).json()["accessToken"]
        if not token:
            raise ValueError("Auth API вернул пустой accessToken")
        self._update_session_headers({"Authorization": f"Bearer {token}"})

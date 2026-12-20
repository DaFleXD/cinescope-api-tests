from requests import Response, Session

from config.base_urls import MOVIES_BASE_URL
from custom_requester.custom_requester import CustomRequester


class GenresApi(CustomRequester):
    def __init__(self, session: Session):
        super().__init__(session, MOVIES_BASE_URL)

    def get_genres(self, expected_status=200, **kwargs) -> Response:
        return self.send_request(
            "GET", "/genres", expected_status=expected_status, **kwargs
        )

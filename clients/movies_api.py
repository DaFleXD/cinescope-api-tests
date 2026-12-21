from requests import Response, Session

from config.base_urls import MOVIES_BASE_URL
from custom_requester.custom_requester import CustomRequester


class MoviesApi(CustomRequester):
    def __init__(self, session: Session):
        super().__init__(session, MOVIES_BASE_URL)

    def get_movies(self, params=None, expected_status=200, **kwargs) -> Response:
        return self.send_request(
            "GET", "/movies", params=params, expected_status=expected_status, **kwargs
        )

    def get_movie(self, movie_id: int, expected_status=200, **kwargs) -> Response:
        return self.send_request(
            "GET", f"/movies/{movie_id}", expected_status=expected_status, **kwargs
        )

    def create_movie(self, data: dict, expected_status=201, **kwargs) -> Response:
        return self.send_request(
            "POST", "/movies", data=data, expected_status=expected_status, **kwargs
        )

    def update_movie(
        self, movie_id: int, data: dict, expected_status=200, **kwargs
    ) -> Response:
        return self.send_request(
            "PATCH",
            f"/movies/{movie_id}",
            data=data,
            expected_status=expected_status,
            **kwargs,
        )

    def delete_movie(self, movie_id: int, expected_status=200, **kwargs) -> Response:
        return self.send_request(
            "DELETE", f"/movies/{movie_id}", expected_status=expected_status, **kwargs
        )

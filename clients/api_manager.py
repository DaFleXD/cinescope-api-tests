from requests import Session

from clients.auth_api import AuthApi
from clients.genres_api import GenresApi
from clients.movies_api import MoviesApi


class ApiManager:
    def __init__(self, session: Session):
        self.session = session
        self.auth_api = AuthApi(session)
        self.movies_api = MoviesApi(session)
        self.genres_api = GenresApi(session)

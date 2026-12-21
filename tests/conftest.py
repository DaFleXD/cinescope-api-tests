import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from requests import Session

from clients.api_manager import ApiManager
from data.movie import MovieData


@pytest.fixture(scope="session")
def api_manager():
    with Session() as session:
        yield ApiManager(session)


@pytest.fixture(scope="session")
def guest_movies(api_manager):
    return api_manager.movies_api


@pytest.fixture(scope="session")
def admin_movies():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    email = os.getenv("CINESCOPE_EMAIL")
    password = os.getenv("CINESCOPE_PASSWORD")
    if not email or not password:
        pytest.fail(
            "Для полного прогона заполните .env по образцу .env.example. "
            "Публичные тесты можно запустить с -m public.",
            pytrace=False,
        )

    # Логин меняет заголовки всей сессии, поэтому у админа она отдельная.
    with Session() as session:
        manager = ApiManager(session)
        manager.auth_api.authenticate({"email": email, "password": password})
        yield manager.movies_api


@pytest.fixture(scope="session")
def genre(api_manager):
    genres = api_manager.genres_api.get_genres().json()
    assert genres, "На стенде нет доступных жанров"
    return genres[0]


@pytest.fixture
def movie_data(genre):
    return MovieData.create(genre["id"])


@pytest.fixture
def created_movie(admin_movies, movie_data):
    movie = admin_movies.create_movie(movie_data).json()
    try:
        yield movie
    finally:
        # Если фильм удалил сам тест, повторный DELETE вернёт 404.
        admin_movies.delete_movie(movie["id"], expected_status=(200, 404))


@pytest.fixture
def deleted_movie_id(admin_movies, created_movie):
    movie_id = created_movie["id"]
    admin_movies.delete_movie(movie_id)
    return movie_id

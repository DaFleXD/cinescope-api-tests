from datetime import datetime

import pytest

from utils.data_generator import DataGenerator

pytestmark = pytest.mark.api


def assert_movie(movie, expected):
    assert isinstance(movie["id"], int) and movie["id"] > 0
    assert {key: movie[key] for key in expected} == expected
    assert isinstance(movie["published"], bool)
    assert 0 <= movie["rating"] <= 5
    assert datetime.fromisoformat(movie["createdAt"]).tzinfo is not None


def assert_error(response, status):
    error = response.json()
    assert error["statusCode"] == status
    assert error["message"]
    assert "id" not in error


@pytest.mark.smoke
class TestMovies:
    def test_create_movie(self, created_movie, movie_data, genre):
        assert_movie(created_movie, movie_data)
        assert created_movie["genre"]["name"] == genre["name"]

    def test_get_movie(self, api_manager, created_movie, movie_data):
        movie_id = created_movie["id"]
        movie = api_manager.movies_api.get_movie(movie_id).json()

        assert_movie(movie, {**movie_data, "id": movie_id})
        assert movie["reviews"] == []

    def test_update_movie(self, admin_movies, api_manager, created_movie, movie_data):
        movie_id = created_movie["id"]
        changes = {"name": DataGenerator.movie_name(), "price": movie_data["price"] + 1}
        expected = {**movie_data, **changes, "id": movie_id}

        updated = admin_movies.update_movie(movie_id, changes).json()

        assert_movie(updated, expected)
        saved = api_manager.movies_api.get_movie(movie_id).json()
        assert_movie(saved, expected)

    def test_delete_movie(self, admin_movies, api_manager, created_movie):
        movie_id = created_movie["id"]
        deleted = admin_movies.delete_movie(movie_id).json()

        assert deleted["id"] == movie_id
        assert deleted["name"] == created_movie["name"]
        response = api_manager.movies_api.get_movie(movie_id, expected_status=404)
        assert_error(response, 404)


@pytest.mark.negative
@pytest.mark.regression
class TestInvalidMovies:
    @pytest.mark.parametrize("field", ["name", "price", "genreId"])
    def test_create_without_required_field(self, admin_movies, movie_data, field):
        del movie_data[field]
        response = admin_movies.create_movie(movie_data, expected_status=400)

        assert_error(response, 400)
        assert field in str(response.json()["message"])

    def test_duplicate_name(self, admin_movies, created_movie, movie_data):
        duplicate = {**movie_data, "price": movie_data["price"] + 1}
        response = admin_movies.create_movie(duplicate, expected_status=409)

        assert_error(response, 409)
        original = admin_movies.get_movie(created_movie["id"]).json()
        assert original["price"] == movie_data["price"]

    def test_invalid_location(self, admin_movies, created_movie):
        movie_id = created_movie["id"]
        response = admin_movies.update_movie(
            movie_id, {"location": "INVALID"}, expected_status=400
        )

        assert_error(response, 400)
        assert "location" in str(response.json()["message"])
        saved = admin_movies.get_movie(movie_id).json()
        assert saved["location"] == created_movie["location"]

    def test_get_deleted_movie(self, api_manager, deleted_movie_id):
        response = api_manager.movies_api.get_movie(
            deleted_movie_id, expected_status=404
        )

        assert_error(response, 404)

    def test_update_deleted_movie(self, admin_movies, deleted_movie_id):
        response = admin_movies.update_movie(
            deleted_movie_id, {"price": DataGenerator.price()}, expected_status=404
        )

        assert_error(response, 404)

    def test_delete_twice(self, admin_movies, deleted_movie_id):
        response = admin_movies.delete_movie(deleted_movie_id, expected_status=404)

        assert_error(response, 404)


@pytest.mark.auth
@pytest.mark.negative
@pytest.mark.regression
class TestAnonymousMovies:
    @pytest.mark.public
    def test_create_without_token(self, api_manager, movie_data):
        response = api_manager.movies_api.create_movie(movie_data, expected_status=401)

        assert_error(response, 401)

    def test_update_without_token(self, api_manager, created_movie):
        movies = api_manager.movies_api
        movie_id = created_movie["id"]
        changes = {"price": created_movie["price"] + 1}
        response = movies.update_movie(movie_id, changes, expected_status=401)

        assert_error(response, 401)
        assert movies.get_movie(movie_id).json()["price"] == created_movie["price"]

    def test_delete_without_token(self, api_manager, created_movie):
        movies = api_manager.movies_api
        movie_id = created_movie["id"]
        response = movies.delete_movie(movie_id, expected_status=401)

        assert_error(response, 401)
        assert movies.get_movie(movie_id).json()["id"] == movie_id

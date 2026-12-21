from datetime import datetime
from math import ceil

import pytest

pytestmark = pytest.mark.api


class TestMoviesList:
    @pytest.mark.public
    @pytest.mark.smoke
    def test_default_page(self, guest_movies):
        result = guest_movies.get_movies().json()

        assert result["page"] == 1
        assert result["pageSize"] == 10
        assert len(result["movies"]) == min(result["count"], result["pageSize"])

    @pytest.mark.public
    @pytest.mark.regression
    @pytest.mark.parametrize("city", ["MSK", "SPB"])
    def test_filter_by_city(self, guest_movies, city):
        params = {"locations": [city], "pageSize": 5}
        result = guest_movies.get_movies(params).json()

        assert result["movies"], f"На стенде нет фильмов для города {city}"
        for movie in result["movies"]:
            assert movie["location"] == city

    @pytest.mark.public
    @pytest.mark.smoke
    @pytest.mark.parametrize("page_size", [1, 20])
    def test_second_page(self, guest_movies, page_size):
        # Новые фильмы на общем стенде должны попадать в конец списка.
        params = {"pageSize": page_size, "createdAt": "asc"}
        first = guest_movies.get_movies({**params, "page": 1}).json()
        second = guest_movies.get_movies({**params, "page": 2}).json()

        assert first["page"] == 1
        assert second["page"] == 2
        assert second["pageSize"] == page_size
        assert second["count"] >= 0
        assert second["pageCount"] == ceil(second["count"] / page_size)

        remaining = max(0, second["count"] - page_size)
        assert len(first["movies"]) == min(page_size, first["count"])
        assert len(second["movies"]) == min(page_size, remaining)

        first_ids = {movie["id"] for movie in first["movies"]}
        second_ids = {movie["id"] for movie in second["movies"]}
        assert len(first_ids) == len(first["movies"])
        assert len(second_ids) == len(second["movies"])
        repeated = first_ids & second_ids
        assert not repeated, f"На обе страницы попали фильмы с ID {repeated}"

    @pytest.mark.regression
    def test_combined_filters(self, guest_movies, created_movie, movie_data):
        price = movie_data["price"]
        params = {
            "minPrice": price - 1,
            "maxPrice": price + 1,
            "genreId": movie_data["genreId"],
            "locations": [movie_data["location"]],
            "published": "true",
            "createdAt": "desc",
            "pageSize": 5,
        }

        result = guest_movies.get_movies(params).json()
        movies = result["movies"]

        movie_ids = [movie["id"] for movie in movies]
        assert created_movie["id"] in movie_ids, "Созданный фильм не попал в выдачу"
        assert len(movies) <= params["pageSize"]
        for movie in movies:
            assert params["minPrice"] <= movie["price"] <= params["maxPrice"]
            assert movie["location"] in params["locations"]
            assert movie["genreId"] == params["genreId"]
            assert movie["published"] is True

    @pytest.mark.public
    @pytest.mark.regression
    @pytest.mark.parametrize("order", ["asc", "desc"])
    def test_sort_by_creation_time(self, guest_movies, order):
        result = guest_movies.get_movies({"createdAt": order}).json()
        dates = [
            datetime.fromisoformat(movie["createdAt"]) for movie in result["movies"]
        ]

        assert len(dates) >= 2, "Для проверки сортировки нужны хотя бы два фильма"
        assert dates == sorted(dates, reverse=order == "desc")


@pytest.mark.public
@pytest.mark.negative
@pytest.mark.regression
class TestInvalidMoviesQuery:
    @pytest.mark.parametrize(
        "params",
        [
            pytest.param({"page": 0}, id="page-zero"),
            pytest.param({"pageSize": 0}, id="size-zero"),
            pytest.param({"pageSize": 21}, id="size-over-limit"),
            pytest.param({"locations": ["INVALID"]}, id="unknown-city"),
            pytest.param({"minPrice": 300, "maxPrice": 100}, id="inverted-prices"),
        ],
    )
    def test_invalid_query(self, guest_movies, params):
        response = guest_movies.get_movies(params, expected_status=400)
        error = response.json()

        assert error["statusCode"] == 400
        assert error["message"]
        assert "movies" not in error

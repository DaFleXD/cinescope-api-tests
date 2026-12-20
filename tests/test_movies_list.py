from datetime import datetime
from math import ceil

import pytest

pytestmark = pytest.mark.api


class TestMoviesList:
    @pytest.mark.public
    @pytest.mark.smoke
    def test_default_page(self, api_manager):
        result = api_manager.movies_api.get_movies().json()

        assert result["page"] == 1
        assert result["pageSize"] == 10
        assert len(result["movies"]) == min(result["count"], result["pageSize"])

    @pytest.mark.public
    @pytest.mark.regression
    @pytest.mark.parametrize("city", ["MSK", "SPB"])
    def test_filter_by_city(self, api_manager, city):
        params = {"locations": [city], "pageSize": 5}
        result = api_manager.movies_api.get_movies(params).json()

        assert result["movies"], f"На стенде нет фильмов для города {city}"
        assert {movie["location"] for movie in result["movies"]} == {city}

    @pytest.mark.public
    @pytest.mark.smoke
    @pytest.mark.parametrize("page_size", [1, 20])
    def test_pagination(self, api_manager, page_size):
        params = {"page": 2, "pageSize": page_size}
        result = api_manager.movies_api.get_movies(params).json()

        assert result["page"] == params["page"]
        assert result["pageSize"] == page_size
        assert result["count"] >= 0
        assert result["pageCount"] == ceil(result["count"] / page_size)
        offset = (result["page"] - 1) * page_size
        expected_size = min(page_size, max(0, result["count"] - offset))
        movies = result["movies"]
        assert len(movies) == expected_size
        assert len({movie["id"] for movie in movies}) == expected_size

    @pytest.mark.regression
    def test_combined_filters(self, api_manager, created_movie, movie_data):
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

        result = api_manager.movies_api.get_movies(params).json()
        movies = result["movies"]

        assert created_movie["id"] in [movie["id"] for movie in movies]
        assert len(movies) <= params["pageSize"]
        for movie in movies:
            assert params["minPrice"] <= movie["price"] <= params["maxPrice"]
            assert movie["location"] in params["locations"]
            assert movie["genreId"] == params["genreId"]
            assert movie["published"] is True

    @pytest.mark.public
    @pytest.mark.regression
    @pytest.mark.parametrize("order", ["asc", "desc"])
    def test_sort_by_creation_time(self, api_manager, order):
        result = api_manager.movies_api.get_movies({"createdAt": order}).json()
        dates = [datetime.fromisoformat(m["createdAt"]) for m in result["movies"]]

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
    def test_invalid_query(self, api_manager, params):
        response = api_manager.movies_api.get_movies(params, expected_status=400)
        error = response.json()

        assert error["statusCode"] == 400
        assert error["message"]
        assert "movies" not in error

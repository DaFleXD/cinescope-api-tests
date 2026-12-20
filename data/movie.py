from utils.data_generator import DataGenerator


class MovieData:
    @staticmethod
    def create(genre_id: int) -> dict:
        return {
            "name": DataGenerator.movie_name(),
            "description": DataGenerator.description(),
            "price": DataGenerator.price(),
            "location": DataGenerator.location(),
            "imageUrl": DataGenerator.image_url(),
            "published": True,
            "genreId": genre_id,
        }

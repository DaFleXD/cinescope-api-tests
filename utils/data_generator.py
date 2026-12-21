from uuid import uuid4

from faker import Faker

fake = Faker("ru_RU")


class DataGenerator:
    @staticmethod
    def movie_name() -> str:
        return f"Тестовый фильм {uuid4().hex}"

    @staticmethod
    def description() -> str:
        return fake.sentence(nb_words=8)

    @staticmethod
    def price() -> int:
        return fake.random_int(min=100, max=900)

    @staticmethod
    def location() -> str:
        return fake.random_element(("MSK", "SPB"))

    @staticmethod
    def image_url() -> str:
        return f"https://example.org/posters/{uuid4().hex}.jpg"

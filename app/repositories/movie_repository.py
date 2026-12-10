from abc import ABC, abstractmethod

from app.models.movie import MovieDetail, MovieOut


class MovieRepository(ABC):
    @abstractmethod
    def list_movies(
        self, title: str | None, genre: str | None, limit: int, skip: int
    ) -> list[MovieOut]: ...

    @abstractmethod
    def get_by_id(self, movie_id: int) -> MovieDetail | None: ...

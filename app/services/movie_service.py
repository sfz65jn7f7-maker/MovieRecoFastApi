from app.models.movie import MovieDetail, MovieOut
from app.repositories.movie_repository import MovieRepository


class MovieNotFoundError(Exception):
    def __init__(self, movie_id: int):
        super().__init__(f"Movie {movie_id} not found")
        self.movie_id = movie_id


class MovieService:
    def __init__(self, repository: MovieRepository):
        self._repository = repository

    def list_movies(
        self, title: str | None, genre: str | None, limit: int, skip: int
    ) -> list[MovieOut]:
        return self._repository.list_movies(title, genre, limit, skip)

    def get_movie(self, movie_id: int) -> MovieDetail:
        movie = self._repository.get_by_id(movie_id)
        if movie is None:
            raise MovieNotFoundError(movie_id)
        return movie

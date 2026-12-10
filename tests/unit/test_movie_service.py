import pytest

from app.models.movie import MovieDetail, MovieOut
from app.repositories.movie_repository import MovieRepository
from app.services.movie_service import MovieNotFoundError, MovieService


class FakeMovieRepository(MovieRepository):
    def __init__(self):
        self._movies = {
            1: MovieDetail(id=1, title="Toy Story", year=1995,
                           genres=["Animation"], avg_rating=3.92, ratings_count=215),
        }

    def list_movies(self, title, genre, limit, skip):
        movies = [MovieOut(**m.model_dump(include=set(MovieOut.model_fields)))
                  for m in self._movies.values()]
        if title:
            movies = [m for m in movies if title.lower() in m.title.lower()]
        return movies[skip: skip + limit]

    def get_by_id(self, movie_id):
        return self._movies.get(movie_id)


def test_get_movie_returns_movie():
    service = MovieService(FakeMovieRepository())
    assert service.get_movie(1).title == "Toy Story"


def test_get_movie_raises_when_missing():
    service = MovieService(FakeMovieRepository())
    with pytest.raises(MovieNotFoundError):
        service.get_movie(999)


def test_list_movies_filters_by_title():
    service = MovieService(FakeMovieRepository())
    result = service.list_movies("toy", None, 20, 0)
    assert [m.id for m in result] == [1]

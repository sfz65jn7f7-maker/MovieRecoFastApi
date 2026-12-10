import pytest

from app.models.movie import MovieDetail
from app.models.rating import RatingCreate, RatingOut
from app.models.user import UserOut
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.user_repository import UserRepository
from app.services.movie_service import MovieNotFoundError
from app.services.rating_service import RatingService
from app.services.user_service import UserNotFoundError


class FakeUserRepository(UserRepository):
    def create(self):
        return UserOut(id=1)

    def get_by_id(self, user_id):
        return UserOut(id=user_id) if user_id == 1 else None


class FakeMovieRepository(MovieRepository):
    def list_movies(self, title, genre, limit, skip):
        return []

    def get_by_id(self, movie_id):
        if movie_id == 10:
            return MovieDetail(id=10, title="Heat", year=1995)
        return None


class FakeRatingRepository(RatingRepository):
    def __init__(self):
        self.saved: dict[tuple[int, int], float] = {}

    def upsert(self, user_id, movie_id, rating):
        self.saved[(user_id, movie_id)] = rating
        return RatingOut(user_id=user_id, movie_id=movie_id, title="Heat", rating=rating)

    def list_by_user(self, user_id, limit, skip):
        return [
            RatingOut(user_id=u, movie_id=m, title="Heat", rating=r)
            for (u, m), r in self.saved.items()
            if u == user_id
        ]


@pytest.fixture
def service():
    return RatingService(FakeRatingRepository(), FakeUserRepository(), FakeMovieRepository())


def test_add_rating_saves_it(service):
    result = service.add_rating(RatingCreate(user_id=1, movie_id=10, rating=4.5))
    assert result.rating == 4.5


def test_add_rating_unknown_user(service):
    with pytest.raises(UserNotFoundError):
        service.add_rating(RatingCreate(user_id=99, movie_id=10, rating=4.0))


def test_add_rating_unknown_movie(service):
    with pytest.raises(MovieNotFoundError):
        service.add_rating(RatingCreate(user_id=1, movie_id=999, rating=4.0))


def test_rating_must_be_half_step():
    with pytest.raises(ValueError):
        RatingCreate(user_id=1, movie_id=10, rating=3.7)


def test_list_ratings_for_unknown_user(service):
    with pytest.raises(UserNotFoundError):
        service.list_user_ratings(99, 20, 0)

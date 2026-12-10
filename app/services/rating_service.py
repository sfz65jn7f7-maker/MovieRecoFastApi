from app.models.rating import RatingCreate, RatingOut
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.user_repository import UserRepository
from app.services.movie_service import MovieNotFoundError
from app.services.user_service import UserNotFoundError


class RatingService:
    def __init__(
        self,
        rating_repository: RatingRepository,
        user_repository: UserRepository,
        movie_repository: MovieRepository,
    ):
        self._ratings = rating_repository
        self._users = user_repository
        self._movies = movie_repository

    def add_rating(self, data: RatingCreate) -> RatingOut:
        if self._users.get_by_id(data.user_id) is None:
            raise UserNotFoundError(data.user_id)
        if self._movies.get_by_id(data.movie_id) is None:
            raise MovieNotFoundError(data.movie_id)
        return self._ratings.upsert(data.user_id, data.movie_id, data.rating)

    def list_user_ratings(self, user_id: int, limit: int, skip: int) -> list[RatingOut]:
        if self._users.get_by_id(user_id) is None:
            raise UserNotFoundError(user_id)
        return self._ratings.list_by_user(user_id, limit, skip)

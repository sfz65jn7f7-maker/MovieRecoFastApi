from abc import ABC, abstractmethod

from app.models.rating import RatingOut


class RatingRepository(ABC):
    @abstractmethod
    def upsert(self, user_id: int, movie_id: int, rating: float) -> RatingOut: ...

    @abstractmethod
    def list_by_user(self, user_id: int, limit: int, skip: int) -> list[RatingOut]: ...

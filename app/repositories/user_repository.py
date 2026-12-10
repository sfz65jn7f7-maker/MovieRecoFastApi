from abc import ABC, abstractmethod

from app.models.user import UserOut


class UserRepository(ABC):
    @abstractmethod
    def create(self) -> UserOut: ...

    @abstractmethod
    def get_by_id(self, user_id: int) -> UserOut | None: ...

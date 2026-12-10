from app.models.user import UserOut
from app.repositories.user_repository import UserRepository


class UserNotFoundError(Exception):
    def __init__(self, user_id: int):
        super().__init__(f"User {user_id} not found")
        self.user_id = user_id


class UserService:
    def __init__(self, repository: UserRepository):
        self._repository = repository

    def create_user(self) -> UserOut:
        return self._repository.create()

    def get_user(self, user_id: int) -> UserOut:
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

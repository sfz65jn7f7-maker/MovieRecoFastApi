from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    ratings_count: int = 0
